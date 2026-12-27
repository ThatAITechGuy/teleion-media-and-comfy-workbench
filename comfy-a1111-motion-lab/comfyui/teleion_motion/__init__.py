"""Teleion Motion Lab. No network, file IO, automatic hooks or checkpoint loading."""
from __future__ import annotations
import json
import numpy as np
import torch
from . import temporal as t
from .clock import fixed, fraction as rational

def arr(a):
    if not isinstance(a,torch.Tensor):raise TypeError('Expected a torch tensor')
    return a.detach().to(device='cpu',dtype=torch.float32).contiguous().numpy()

def out(a):return torch.from_numpy(np.ascontiguousarray(a,dtype=np.float32))
def integer(v,a,b):return ('INT',{'default':v,'min':a,'max':b,'step':1})
def real(v,a=0.,b=1.,step=.01):return ('FLOAT',{'default':v,'min':a,'max':b,'step':step})
def string(v=''):return ('STRING',{'default':v,'multiline':False})
def option(*choices):return (list(choices),)
def fmt(obj):return json.dumps(obj,allow_nan=False,sort_keys=True,separators=(',',':'))

class Base:
    CATEGORY='Teleion/Motion'
    FUNCTION='render'

class Calibration(Base):
    """A deterministic translating relief with corresponding masks and tangent normals."""
    @classmethod
    def INPUT_TYPES(cls):return {'required':{'frames':integer(12,1,48),'width':integer(320,64,1024),'height':integer(192,64,1024)}}
    RETURN_TYPES=('IMAGE','MASK','MASK','IMAGE','MASK')
    RETURN_NAMES=('picture','object','distance','tangent_normal','roughness')
    def render(self,frames,width,height):
        if not 1<=frames<=48 or min(height,width)<64 or max(height,width)>1024:raise ValueError('Select a supported chart size')
        x,y=t.grid(height,width);y=(height/2-y)/height;x=(x-width/2)/height
        background=np.ones((*x.shape,3),dtype='f')*(.53+.18*y[:,:,None])
        background*=np.array([.45,.71,.78],dtype='f')
        courses=((np.floor(11*y)+np.floor((x+.05*np.floor(11*y))*7))%2)*.035
        line=np.where(np.abs(np.cos(34*y))>.98,.6,1.)
        background=(background+courses[:,:,None])*line[:,:,None]
        images=[];mask=[];distances=[];normals=[];roughness=[]
        for i in range(frames):
            u=i/max(1,frames-1)
            a=(x+.34-.68*u)/.305;b=(y-.055)/.305
            radius=np.hypot(a,b);z=np.sqrt(np.clip(1-radius**2,0,1))
            m=np.clip((1-radius)*height*.305+.5,0,1)
            normal=np.stack([a,b,z],axis=2)
            normal[radius>1]=[0.,0.,1.]
            # A shallow rotating lathe pattern produces a sharp footprint test.
            groove=.18*np.sin(64*a+2*np.sin(21*b))
            normal[:,:,0]+=groove*m
            normal/=np.maximum(1e-7,np.linalg.norm(normal,axis=2,keepdims=True))
            lum=np.clip(normal@np.array([-.4,.6,.69],dtype='f'),0,1)
            shine=np.clip(normal@np.array([-.22,.32,.921],dtype='f'),0,1)**72
            lit=(.12+.78*lum[:,:,None])*np.array([.91,.33,.092],dtype='f')+.58*shine[:,:,None]
            base=background.copy()
            shadow=np.exp(-((a-.28)**2*1.35+(b+1.15)**2*24))*.43
            base=base*(1.-shadow[:,:,None])
            result=(1-m[:,:,None])*base+m[:,:,None]*lit
            images.append(t.encode(result));mask.append(m);distances.append(.87*(1-m)+(.34-.12*z)*m)
            normals.append(normal*.5+.5);roughness.append(.81-.53*m)
        return tuple(out(np.stack(v))for v in (images,mask,distances,normals,roughness))

class Sheet(Base):
    @classmethod
    def INPUT_TYPES(cls):return {'required':{'sheet':('IMAGE',),'columns':integer(4,1,32),'rows':integer(2,1,32)}}
    RETURN_TYPES=('IMAGE',)
    def render(self,sheet,columns,rows):
        if sheet.ndim!=4 or sheet.shape[0]!=1 or sheet.shape[-1]!=3:raise ValueError('Use exactly one RGB contact sheet')
        _,h,w,c=sheet.shape
        if min(columns,rows)<1 or h%rows or w%columns:raise ValueError('The grid must divide the image exactly')
        return (sheet[0].reshape(rows,h//rows,columns,w//columns,c).permute(0,2,1,3,4).reshape(rows*columns,h//rows,w//columns,c).contiguous(),)

class FrameClock(Base):
    @classmethod
    def INPUT_TYPES(cls):return {'required':{'images':('IMAGE',),'input_fps':string('30'),'output_fps':string('24'),'cuts':string('')}}
    RETURN_TYPES=('IMAGE','STRING','STRING')
    RETURN_NAMES=('frames','cut_starts','timing_report')
    def render(self,images,input_fps,output_fps,cuts):
        if images.ndim!=4 or images.shape[0]<1 or images.shape[-1]!=3:raise ValueError('Use one nonempty RGB batch')
        count=len(images)
        starts=t.cut_list(cuts,count)
        src=rational(input_fps);target=rational(output_fps)
        if not 0<target<=src:raise ValueError('Use positive output FPS no greater than source. Interpolate separately for higher rates.')
        timeline=list(fixed(count,src,target))
        indexes=[s.source_index for s in timeline]
        at=sorted({next((i for i,k in enumerate(indexes)if k>=c),len(indexes))for c in starts if c>0})
        at=[i for i in at if i<len(indexes)]
        report=dict(input_count=count,output_count=len(indexes),source_indices=indexes,
                    input_fps=str(src),output_fps=str(target),input_s=str(count/src),output_s=str(len(indexes)/target),cut_starts=at)
        where=torch.tensor(indexes,device=images.device,dtype=torch.long)
        return images.index_select(0,where),','.join(map(str,at)),fmt(report)

class SequenceNoise:
    def __init__(self,guide,seed,mode,amount,starts):
        self.guide=guide
        self.seed=seed
        self.mode=mode
        self.amount=amount
        self.starts=starts
    def generate_noise(self,input_latent):
        latent=input_latent['samples']
        if latent.is_nested or latent.ndim!=4:
            raise ValueError('Only 4D image batches are supported. Keep native video or nested latent noise on its native sampler.')
        indices=input_latent.get('batch_index')
        if indices is not None and list(map(int,indices))!=list(range(len(latent))):
            raise ValueError('Supply the original ordered image batch. Repeated or shuffled batch indices change temporal meaning.')
        v,_=t.noise(self.guide,tuple(latent.shape),self.seed,self.mode,self.amount,self.starts)
        return out(v).to(dtype=latent.dtype,device='cpu')

class Noise(Base):
    @classmethod
    def INPUT_TYPES(cls):
        return {'required':{'images':('IMAGE',),'mode':option('transport','fresh','screen'),'noise_key':integer(37061,0,4294967295),
                            'correlation':real(.95),'cuts':string('')}}
    RETURN_TYPES=('NOISE',)
    RETURN_NAMES=('noise',)
    def render(self,images,mode,noise_key,correlation,cuts):
        a=t.checked(arr(images))
        return (SequenceNoise(a,int(noise_key),mode,correlation,t.cut_list(cuts,len(a))),)

class InspectNoise(Base):
    @classmethod
    def INPUT_TYPES(cls):return {'required':{'noise':('NOISE',),'guides':('IMAGE',),'downsample':integer(8,1,32)}}
    RETURN_TYPES=('IMAGE','STRING')
    RETURN_NAMES=('preview','report')
    def render(self,noise,guides,downsample):
        if not isinstance(noise,SequenceNoise):raise ValueError('Connect Teleion Shot Noise')
        b,h,w,c=guides.shape
        shape=(b,4,max(1,h//downsample),max(1,w//downsample))
        values,mask=t.noise(noise.guide,shape,noise.seed,noise.mode,noise.amount,noise.starts)
        x=out(values[:,:3]).permute(0,2,3,1)
        y=torch.nn.functional.interpolate(x.permute(0,3,1,2),size=(h,w),mode='nearest')
        return (.5+.17*y.permute(0,2,3,1)).clamp(0,1),fmt(dict(mode=noise.mode,shape=shape,reused=[round(float(v.mean()),5)for v in mask]))

class Stabilize(Base):
    @classmethod
    def INPUT_TYPES(cls):return {'required':{'source':('IMAGE',),'edited':('IMAGE',),'history':real(.35),'cuts':string('')}}
    RETURN_TYPES=('IMAGE','MASK')
    RETURN_NAMES=('result','eligible_history')
    def render(self,source,edited,history,cuts):
        result,mask=t.stabilize(arr(source),arr(edited),history,t.cut_list(cuts,len(source)))
        return out(result),out(mask)

class MicroSurface(Base):
    CATEGORY='Teleion/Material'
    @classmethod
    def INPUT_TYPES(cls):
        return {'required':{'normal':('IMAGE',),'roughness':('MASK',),'footprint':integer(3,1,32),'compensation':real(.3,0.,2.)}}
    RETURN_TYPES=('IMAGE','MASK','MASK')
    RETURN_NAMES=('filtered_normals','roughness','normal_spread')
    def render(self,normal,roughness,footprint,compensation):
        return tuple(map(out,t.microfilter(arr(normal),arr(roughness),footprint,compensation)))

class Fog(Base):
    CATEGORY='Teleion/Material'
    @classmethod
    def INPUT_TYPES(cls):
        return {'required':{'images':('IMAGE',),'distance':('MASK',),'distance_scale':real(70.,0.,100000.,1.),
                    'extinction':real(.017,0.,3.,.001),'red':real(.83),'green':real(.88),'blue':real(.94),'convention':option('white far','white near')}}
    RETURN_TYPES=('IMAGE','MASK')
    RETURN_NAMES=('picture','transmission')
    def render(self,images,distance,distance_scale,extinction,red,green,blue,convention):
        return tuple(map(out,t.atmosphere(arr(images),arr(distance),extinction,distance_scale,(red,green,blue),convention)))

class Outline(Base):
    CATEGORY='Teleion/Material'
    @classmethod
    def INPUT_TYPES(cls):return {'required':{'images':('IMAGE',),'mask':('MASK',),'distance':('MASK',),'width':integer(4,1,64),'strength':real(.9)}}
    RETURN_TYPES=('IMAGE','MASK')
    RETURN_NAMES=('picture','outer_band')
    def render(self,images,mask,distance,width,strength):
        return tuple(map(out,t.rim(arr(images),arr(mask),arr(distance),width,strength)))

class MaskView(Base):
    @classmethod
    def INPUT_TYPES(cls):return {'required':{'plane':('MASK',)}}
    RETURN_TYPES=('IMAGE',)
    def render(self,plane):return (plane.unsqueeze(-1).expand(-1,-1,-1,3).contiguous(),)

class Strip(Base):
    @classmethod
    def INPUT_TYPES(cls):return {'required':{'images':('IMAGE',),'columns':integer(4,1,32)}}
    RETURN_TYPES=('IMAGE',)
    def render(self,images,columns):
        n,h,w,c=images.shape
        if not n or n%columns:raise ValueError('Select a column count dividing the number of frames')
        return (images.reshape(n//columns,columns,h,w,c).permute(0,2,1,3,4).reshape(1,n//columns*h,columns*w,c).contiguous(),)

_registry=[
 ('TLCalibration',Calibration,'Moving material chart'),('TLSheetFrames',Sheet,'Split contact sheet'),
 ('TLFrameClock',FrameClock,'Frame clock'),('TLShotNoise',Noise,'Shot noise'),
 ('TLNoisePreview',InspectNoise,'Inspect shot noise'),('TLEditHistory',Stabilize,'Motion-aligned edit history'),
 ('TLMicroSurface',MicroSurface,'Normal and roughness filter'),('TLAtmosphere',Fog,'Single-layer atmosphere'),
 ('TLEdgeBand',Outline,'Depth-weighted edge band'),('TLMaskView',MaskView,'Inspect mask'),('TLContactSheet',Strip,'Contact sheet')]
NODE_CLASS_MAPPINGS={n:c for n,c,_ in _registry}
NODE_DISPLAY_NAME_MAPPINGS={n:'Teleion • '+title for n,_,title in _registry}
__all__=['NODE_CLASS_MAPPINGS','NODE_DISPLAY_NAME_MAPPINGS']

class Bridge:
    CATEGORY='Teleion/Motion'
    FUNCTION='render'
    @classmethod
    def INPUT_TYPES(cls):
        return {'required':{'before':('IMAGE',),'after':('IMAGE',),'context_frames':integer(16,1,96),'gap_frames':integer(24,1,240)}}
    RETURN_TYPES=('IMAGE','MASK','INT','INT','INT','INT')
    RETURN_NAMES=('bridge_strip','gap_mask','width','height','padded_length','usable_length')
    def render(self,before,after,context_frames,gap_frames):
        if before.ndim!=4 or after.ndim!=4 or before.shape[1:]!=after.shape[1:] or before.shape[-1]!=3:raise ValueError('Use matched RGB frame sizes.')
        n=context_frames;g=gap_frames
        if n<1 or g<1 or min(len(before),len(after))<n:raise ValueError('Insufficient context or empty gap')
        h,w=before.shape[1:3]
        if h%16 or w%16:raise ValueError('Use dimensions divisible by 16 before creating the bridge')
        length=n*2+g;pad=(1-length)%4
        z=before.new_full((g,h,w,3),.5)
        strip=torch.cat([before[-n:],z,after[:n],after[n-1:n].expand(pad,-1,-1,-1)],0)
        mask=before.new_zeros((length+pad,h,w));mask[n:n+g]=1
        return strip,mask,w,h,length+pad,length

class Trim:
    CATEGORY='Teleion/Motion'
    FUNCTION='render'
    @classmethod
    def INPUT_TYPES(cls):return {'required':{'images':('IMAGE',),'length':integer(1,1,65536)}}
    RETURN_TYPES=('IMAGE',)
    def render(self,images,length):
        if not 0<length<=len(images):raise ValueError('Check the generated frame count before removing padding')
        return (images[:length],)
NODE_CLASS_MAPPINGS.update({'TLBridgeStrip':Bridge,'TLTrimPadding':Trim})
NODE_DISPLAY_NAME_MAPPINGS.update({'TLBridgeStrip':'Teleion • Bridge context and mask','TLTrimPadding':'Teleion • Remove tail padding'})
