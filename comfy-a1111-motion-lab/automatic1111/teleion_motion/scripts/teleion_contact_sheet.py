"""Manual AUTOMATIC1111 img2img script for a small, original contact sheet.

No downloading, folder traversal, API call or background operation. Uses the
checkpoint and controls the operator has already selected in the host.
"""
from __future__ import annotations
from copy import copy
import math
import gradio as gr
import numpy as np
from PIL import Image
from modules import scripts, processing, shared

# The release builder embeds the same array primitives used by the ComfyUI edition.
import cv2 as cv

def fraction(v, label):
    if not math.isfinite(v) or v<0 or v>1:
        raise ValueError(f'{label} must be between zero and one')
    return float(v)

def cut_list(value, count):
    if count<1:raise ValueError('Empty shot')
    if not value.strip():return {0}
    parts=[s.strip() for s in value.split(',')]
    if any(not s.isdecimal() for s in parts):raise ValueError('Use frame numbers separated by commas')
    cuts={int(s)for s in parts}
    if max(cuts)>=count:raise ValueError(f'Shot start is outside the batch of {count} frames')
    return cuts|{0}

def grid(h,w):
    y,x=np.indices((h,w),dtype=np.float32)
    return x,y

def guide(image, limit=640):
    h,w=image.shape[:2]
    scale=min(1.,limit/max(w,h))
    if scale<1.:
        image=cv.resize(image,(max(1,round(w*scale)),max(1,round(h*scale))),interpolation=cv.INTER_AREA)
    a=image@np.array([.2126,.7152,.0722],dtype='f')
    return np.rint(a*255).astype('u1')

def pair(a,b,out_h,out_w, tolerance=14):
    """Map current source pixels to the previous source. Gate inconsistent motion."""
    if a.shape!=b.shape:raise ValueError('Source shapes changed within a shot')
    if min(a.shape)<8:raise ValueError('Motion guides must be at least 8 pixels along both dimensions')
    h,w=a.shape
    params=dict(pyr_scale=.5,levels=3,winsize=15,iterations=3,poly_n=5,poly_sigma=1.2,flags=0)
    f=cv.calcOpticalFlowFarneback(a,b,None,**params)
    r=cv.calcOpticalFlowFarneback(b,a,None,**params)
    if np.array_equal(a,b):
        x,y=grid(out_h,out_w)
        return x,y,np.ones_like(x,dtype=bool)
    x,y=grid(h,w)
    xx=x+f[:,:,0];yy=y+f[:,:,1]
    delta=f+cv.remap(r,xx,yy,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    prev=cv.remap(b,xx,yy,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    mask=(delta[:,:,0]**2+delta[:,:,1]**2<.85**2)&(np.abs(a.astype('i2')-prev)<=tolerance)
    mask&=(xx>=0)&(yy>=0)&(xx<=w-1)&(yy<=h-1)
    if (h,w)!=(out_h,out_w):
        f=cv.resize(f,(out_w,out_h),interpolation=cv.INTER_LINEAR)
        f[:,:,0]*=out_w/w;f[:,:,1]*=out_h/h
        mask=cv.resize(mask.astype('u1'),(out_w,out_h),interpolation=cv.INTER_NEAREST).astype(bool)
        x,y=grid(out_h,out_w)
    xx=x+f[:,:,0];yy=y+f[:,:,1]
    mask&=(xx>=0)&(yy>=0)&(xx<=out_w-1)&(yy<=out_h-1)
    return xx,yy,mask

def blend_step(current,edited,previous,prior_edit,mix):
    mix=fraction(mix,'History weight')
    if len({x.shape for x in (current,edited,previous,prior_edit)})!=1:raise ValueError('Source and edit sizes must agree')
    h,w=current.shape[:2]
    if mix==0:return edited.copy(),np.zeros((h,w),dtype='f')
    x,y,ok=pair(guide(current),guide(previous),h,w)
    prior=cv.remap(prior_edit-previous,x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    alpha=ok[:,:,None].astype('f')*mix
    sample=np.clip(edited+alpha*(prior-(edited-current)),0,1)
    return sample,ok.astype('f')



def split_sheet(image,columns,rows):
    w,h=image.size
    if columns<1 or rows<1 or w%columns or h%rows:
        raise ValueError('The contact sheet must divide exactly into the requested grid.')
    a=w//columns;b=h//rows
    return [image.crop((x*a,y*b,(x+1)*a,(y+1)*b))for y in range(rows) for x in range(columns)]

def create_strip(frames,cols):
    w,h=frames[0].size
    output=Image.new('RGB',(cols*w,math.ceil(len(frames)/cols)*h))
    for i,im in enumerate(frames):output.paste(im,((i%cols)*w,(i//cols)*h))
    return output

def as_float(img):
    return np.asarray(img.convert('RGB'),dtype=np.float32)/255

class Script(scripts.Script):
    def title(self):return 'Teleion | Shot from a contact sheet'
    def show(self,is_img2img):return is_img2img
    def ui(self,is_img2img):
        return [
            gr.Slider(label='Sheet columns',minimum=1,maximum=8,value=4,step=1),
            gr.Slider(label='Sheet rows',minimum=1,maximum=8,value=2,step=1),
            gr.Dropdown(label='Seed schedule',choices=['One per shot','One per frame'],value='One per shot'),
            gr.Textbox(label='Cut starts, zero-based. Example 4,9',value=''),
            gr.Slider(label='History weight. Zero disables reuse',minimum=0,maximum=.85,value=.30,step=.05),
            gr.Checkbox(label='Return one contact sheet first',value=True)
        ]

    def run(self,p,columns,rows,schedule,cuts,history,sheet_first):
        if not getattr(p,'init_images',None) or len(p.init_images)!=1:
            raise ValueError('Select one RGB contact sheet in ordinary img2img.')
        if any(getattr(p,key,None)is not None for key in ('image_mask','mask')):
            raise ValueError('Inpainting masks need their own alignment. Use ordinary img2img.')
        cols=int(columns);rows=int(rows)
        if not(1<=cols<=8 and 1<=rows<=8):raise ValueError('Grid dimensions outside the UI range')
        if schedule not in ('One per frame','One per shot'):raise ValueError('Unknown schedule')
        fraction(float(history),'History weight')
        frames=split_sheet(p.init_images[0].convert('RGB'),cols,rows)
        starts=cut_list(cuts,len(frames))
        w=int(p.width);h=int(p.height)
        if w<8 or h<8 or w*frames[0].height!=h*frames[0].width:
            raise ValueError('Set the img2img width and height to the shape of ONE tile, without changing aspect.')
        processing.fix_seed(p);base=int(p.seed)
        output=[];seeds=[];info=[]
        previous=None;last_edit=None;shot=0
        shared.state.job_count=len(frames)
        for i,img in enumerate(frames):
            if shared.state.interrupted or getattr(shared.state,'stopping_generation',False):break
            if shared.state.skipped:break
            if i in starts:
                previous=last_edit=None;shot=i
            shared.state.job=f'Contact sheet {i+1} of {len(frames)}'
            # A shallow per-frame run isolates assignments without copying the host's model.
            q=copy(p);q.batch_size=1;q.n_iter=1
            q.seed=(base+(i if schedule=='One per frame' else shot))%4294967294
            q.extra_generation_params=dict(getattr(p,'extra_generation_params',{})or{})
            q.extra_generation_params.update({'TL sheet tile':i,'TL shot':shot,'TL history':float(history)})
            q.do_not_save_samples=True;q.do_not_save_grid=True
            q.init_images=[img.resize((w,h),Image.Resampling.LANCZOS)]
            current=as_float(q.init_images[0])
            original=processing.process_images(q)
            if shared.state.interrupted or shared.state.skipped or getattr(shared.state,'stopping_generation',False):break
            frames_out=getattr(original,'images',[])
            first=int(getattr(original,'index_of_first_image',0))
            if not 0<=first<len(frames_out):raise RuntimeError('Host returned no image for tile '+str(i))
            edited=frames_out[first].convert('RGB')
            if edited.size!=(w,h):raise ValueError('An extension changed the output resolution. Check the per-tile size.')
            a=as_float(edited)
            if previous is not None and history:
                a,_=blend_step(current,a,previous,last_edit,float(history))
            previous=current;last_edit=a
            output.append(Image.fromarray(np.rint(255*a).clip(0,255).astype('u1')))
            seeds.append(int(getattr(original,'seed',q.seed)))
            info.append(getattr(original,'info','')or'')
        if not output:raise RuntimeError('Stopped before the first completed tile.')
        index=0
        if sheet_first and len(output)>1:
            output.insert(0,create_strip(output,cols));info.insert(0,'Contact sheet of completed results');index=1
        message=f'{len(seeds)} of {len(frames)} frames. {schedule}. First seed {seeds[0]}. History {history}.'
        return processing.Processed(p,output,seed=seeds[0],info=message,all_seeds=seeds,
                    all_prompts=[p.prompt]*len(seeds),all_negative_prompts=[p.negative_prompt]*len(seeds),
                    index_of_first_image=index,infotexts=info)
