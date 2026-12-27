"""Spatial and temporal primitives. Only process arrays supplied in the current call."""
from __future__ import annotations
import math
import numpy as np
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

def checked(array, ndim=4):
    x=np.asarray(array,dtype=np.float32)
    if x.ndim!=ndim or not x.size or (ndim==4 and x.shape[-1]!=3):
        raise ValueError('Expected RGB images [batch,height,width,3] or masks [batch,height,width]')
    if not np.isfinite(x).all():raise ValueError('Found nonfinite pixels')
    if x.min()<0 or x.max()>1:raise ValueError('Supply normalized image values between zero and one')
    return x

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

def unique_pairs(x,y,keep):
    """One predecessor per output, one output per predecessor. Ties prefer the first output."""
    h,w=keep.shape
    a=np.rint(x).astype('i');b=np.rint(y).astype('i')
    good=keep&(a>=0)&(b>=0)&(a<w)&(b<h)
    dst=np.flatnonzero(good)
    src=(a[good]+w*b[good]).ravel()
    d=(x[good]-a[good])**2+(y[good]-b[good])**2
    order=np.lexsort((dst,d,src))
    if not order.size:return dst,src
    select=order[np.r_[True,np.diff(src[order])!=0]]
    return dst[select],src[select]

def noise(guide_rgb,shape,seed,mode,amount,starts):
    """Return CPU float32 noise for flat image latents and a mask of reused coordinates."""
    guide_rgb=checked(guide_rgb)
    if len(shape)!=4 or min(shape)<1 or int(shape[0])!=len(guide_rgb):
        raise ValueError('Use a 4D image latent batch [B,C,H,W] with exactly one guide per latent')
    if not 0<=int(seed)<2**64:raise ValueError('Expected an unsigned 64-bit seed')
    if mode not in ('fresh','screen','transport'):raise ValueError('Unknown noise mode')
    amount=fraction(amount,'Correlation')
    n,c,h,w=map(int,shape)
    value=np.empty((n,c,h,w),dtype='f')
    mask=np.zeros((n,h,w),dtype='f')
    carry=math.sqrt(1.-amount**2)
    prev=None
    initial=0
    for i in range(n):
        if i in starts:initial=i
        random_index=initial if mode=='screen'else i
        rng=np.random.default_rng(np.random.SeedSequence([int(seed),random_index]))
        frame=rng.standard_normal((c,h,w),dtype=np.float32)
        if mode=='transport':
            now=guide(guide_rgb[i])
            if i not in starts and amount>0:
                x,y,ok=pair(now,prev,h,w)
                dst,src=unique_pairs(x,y,ok)
                frame.reshape(c,-1)[:,dst]=amount*value[i-1].reshape(c,-1)[:,src]+carry*frame.reshape(c,-1)[:,dst]
                mask[i].ravel()[dst]=1.
            prev=now
        elif mode=='screen' and i not in starts:mask[i].fill(1.)
        value[i]=frame
    return value,mask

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

def stabilize(source,edits,weight,starts):
    s=checked(source);z=checked(edits)
    if z.shape!=s.shape:raise ValueError('Source and edited batches must match exactly')
    fraction(weight,'History weight')
    result=np.empty_like(z);valid=np.zeros(s.shape[:-1],dtype='f')
    for i in range(len(s)):
        if i==0 or i in starts:result[i]=z[i]
        else:result[i],valid[i]=blend_step(s[i],z[i],s[i-1],result[i-1],weight)
    return result,valid

def decode(x):
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)

def encode(x):
    x=np.clip(x,0,1)
    return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055).astype('f')

def atmosphere(images,distance,beta,span,air,convention):
    images=checked(images);distance=checked(distance,3)
    if distance.shape!=images.shape[:3]:raise ValueError('Distance and image resolution must agree')
    if not all(math.isfinite(v)and v>=0 for v in (beta,span)):raise ValueError('Nonnegative extinction and distance required')
    if convention not in ('white far','white near'):raise ValueError('Check distance convention')
    air=decode(np.array([fraction(q,'Air color')for q in air],dtype='f'))
    d=distance if convention=='white far' else 1-distance
    trans=np.exp(-float(beta)*float(span)*d).astype('f')
    color=encode(decode(images)*trans[:,:,:,None]+air*(1-trans[:,:,:,None]))
    return color,trans

def microfilter(normals,roughness,stride,amount):
    """Filter tangent normals and compensate roughness heuristically for a lost normal spread."""
    n=checked(normals)*2-1;r=checked(roughness,3)
    if n.shape[:3]!=r.shape:raise ValueError('Roughness and normals must use the same sampling grid')
    if type(stride)is not int or stride<1:raise ValueError('Positive integer footprint required')
    if not math.isfinite(amount)or amount<0:raise ValueError('Nonnegative compensation required')
    norm=np.linalg.norm(n,axis=3,keepdims=True)
    if (norm<1e-5).any():raise ValueError('Undefined input normal. Replace with a unit vector before filtering.')
    n/=norm
    h,w=r.shape[1:]
    hh=max(1,(h+stride-1)//stride);ww=max(1,(w+stride-1)//stride)
    def avg(a):
        return np.stack([cv.resize(t,(ww,hh),interpolation=cv.INTER_AREA)for t in a])
    mu=avg(n)
    length=np.linalg.norm(mu,axis=3)
    v=np.maximum(0,1-np.minimum(length,1))
    n1=mu/np.maximum(length[:,:,:,None],1e-7)
    n1[length<1e-5]=[0.,0.,1.]
    r1=np.clip(avg(r**4)+amount*v,0,1)**.25
    return np.clip(.5+.5*n1,0,1).astype('f'),r1.astype('f'),v.astype('f')

def rim(images,mask,depth,width,strength):
    a=checked(images);m=checked(mask,3);d=checked(depth,3)
    if m.shape!=d.shape or m.shape!=a.shape[:-1]:raise ValueError('Match all frames, sizes and masks')
    if not 1<=width<=64:raise ValueError('Width must be in 1 to 64 pixels')
    k=cv.getStructuringElement(cv.MORPH_ELLIPSE,(width*2+1,width*2+1))
    ring=np.stack([cv.dilate(v,k)for v in m])-m
    q=fraction(strength,'Strength')*ring*(1-.75*d)
    tint=np.stack([.45+.45*d,.91-.21*d,1-.72*d],axis=-1)
    img=encode(1-(1-decode(a))*(1-tint*q[:,:,:,None]))
    return np.where(q[:,:,:,None]>0,img,a),ring
