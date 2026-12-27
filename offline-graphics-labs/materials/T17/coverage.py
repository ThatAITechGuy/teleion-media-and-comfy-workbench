"""Ten analytic coverage masks and four controls. Python 3.10+, NumPy, Pillow."""
from pathlib import Path
import csv, json, hashlib
import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent
SIZE=256
SS=4
NAMES=['Willow','Serrated','Lobed','Reed','Compound','Fern','Notched','Cluster','Needles','Forked']
def leaf(k,x,y):
    # A thin stem and a parametric blade between y=.04 and .80.
    cx=.50+.032*np.sin(5*y+.4*k)+.052*np.sin(2.9*y+2*k)
    dx=x-cx
    t=(y-.04)/.76
    stem=(abs(dx)<.004+.0009*(k%4))&(y>.27)&(y<.961)
    theta=np.arctan2((y-.45)*.91,dx)
    w=np.maximum(np.sin(np.pi*np.clip(t,0,1)),0)**(.62+.04*(k%5))
    span=[.092,.203,.281,.037,.20,.248,.216,.227,.202,.246][k]
    if k in (4,5,8):
        profile=np.zeros_like(x,dtype=bool)
        distance=np.abs(dx)
        for j in range([5,9,16][(4,5,8).index(k)]):
            n=[5,9,16][(4,5,8).index(k)]
            mid=.147+j*(.622/(n-1))
            length=span*(.69+.68*np.sin(j/(n-1)*np.pi))
            u=distance/length
            curve=mid-.121*u-.027*np.sin(u*3.14159)
            thickness=[.048,.021,.005][(4,5,8).index(k)]
            profile|=(u<1)&(abs(y-curve)<thickness*(1-u*.55)*np.sin(np.pi*np.clip(u,0,1))**.35)
        return stem|profile|((abs(dx)<.006)&(y>.06)&(y<.94))
    if k==1:w*=.91+.09*np.cos(31*np.pi*t)
    if k==2:w*=.68+.32*np.cos(9*theta+.22)
    if k==6:w*=.86+.14*np.sin(8.5*np.pi*t)
    if k==7:
        width=.07*(1+.2*np.sin(11*t))
        return stem|((np.abs(dx-.21*(1-t))<width*w)|(np.abs(dx+.26*(1-t))<width*w)|(abs(dx)<width*w))&(t>0)&(t<1)
    if k==9:w*=.87+.13*np.cos(10*theta)
    v=(abs(dx)<span*w)&(t>.0)&(t<1.)
    if k==6:
        for side in [-1,1]:
            for j in range(4):
                v&=((dx-side*.094)**2/.00075+(y-.21-.128*j)**2/.0016)>1
    if k==9:v&=~((t<.59)&(np.abs(dx)<.09*(.59-t)))
    return v|stem

def u8(a):
    return np.floor(np.clip(a,0,1)*255+.5).astype('uint8')

def make(k):
    g=(np.arange(SIZE*SS)+.5)/(SIZE*SS)
    x,y=np.meshgrid(g,g)
    bits=leaf(k,x,y)
    return u8(bits.reshape(SIZE,SS,SIZE,SS).mean(axis=(1,3)))

def controls():
    y,x=np.indices((256,256))
    for n,m in [('empty',x<0),('solid',x>=0),('thread',x==126),('checker',(x+y)%2==0)]:
        yield n,m.astype('uint8')*255

def correction(v,count,denom):
    values,nums=np.unique(v[v>0],return_counts=True)
    choices=[(1.,int((v>=.5).sum())),(0.,0)]
    total=0
    for level,num in zip(values[::-1],nums[::-1]):
        total+=int(num)
        choices.append((float(.5/level*(1+1e-12)),total))
    def score(pair):
        scale,n=pair
        return abs(n*denom-count*v.size),abs(scale-1),scale
    scale,want=min(choices,key=score)
    out=u8(v*scale)
    assert int((out>=128).sum())==want
    return out,scale

def lower_rows(v):
    # A visibly occupied row does not establish full topological connectivity.
    n=v.shape[0]
    cols=np.abs((np.arange(n)+.5)/n-.5)<.204
    ys=(np.arange(n)+.5)/n
    band=(ys>=.8)&(ys<=.965)
    return int((v[band][:,cols]>=128).any(axis=1).sum()),int(band.sum())

def run():
    root=BASE/'maps'
    root.mkdir(exist_ok=True)
    rows=[];hashes={}
    for index,(name,source) in enumerate([(n,make(k))for k,n in enumerate(NAMES)]+list(controls())):
        coeff=int((source>=128).sum())
        def write(label,arr):
            q=root/(name.lower()+'-'+label+'.png')
            Image.fromarray(arr).save(q,format='PNG',optimize=False)
            with Image.open(q)as im:
                assert im.mode=='L' and np.array_equal(np.asarray(im),arr)
            hashes[q.name]=hashlib.sha256(q.read_bytes()).hexdigest()
        write('src',source)
        a=source.astype(float)/255
        for level in range(1,7):
            n=a.shape[0]//2
            a=a.reshape(n,2,n,2).mean(axis=(1,3))
            before=u8(a)
            after,weight=correction(a,coeff,source.size)
            row=dict(name=name,is_control=index>=10,level=level,side=n,source_pixels=coeff,
                     target_fraction=coeff/source.size,scale=weight)
            for key,arr in [('plain',before),('fit',after)]:
                write(key+'-'+str(level),arr)
                passes=int((arr>=128).sum())
                stem,band=lower_rows(arr)
                row[key+'_count']=passes
                row[key+'_error_pp']=100*abs(passes/arr.size-coeff/source.size)
                row[key+'_stem_rows']=stem
                row['checked_stem_rows']=band
            assert row['fit_error_pp']<=row['plain_error_pp']+1e-14
            if name in ('empty','solid'):assert row['plain_error_pp']==row['fit_error_pp']==0
            if name=='checker':assert row['fit_error_pp']==50
            rows.append(row)
    data=[r for r in rows if not r['is_control']]
    def mean(measure):return float(np.mean([r[measure] for r in data]))
    summary={'source_side':256,'leaf_cases':len(data),'control_cases':len(rows)-len(data),'cutoff_byte':128,
       'mean_plain_error_pp':mean('plain_error_pp'),'mean_fit_error_pp':mean('fit_error_pp'),
       'improved':sum(r['plain_error_pp']>r['fit_error_pp'] for r in data),
       'stem_better':sum(r['plain_stem_rows']<r['fit_stem_rows']for r in data),
       'stem_worse':sum(r['plain_stem_rows']>r['fit_stem_rows']for r in data),
       'fit_no_lower_rows':sum(r['fit_stem_rows']==0 for r in data),
       'texture_count':len(hashes)}
    assert summary['mean_fit_error_pp']<summary['mean_plain_error_pp']
    print(summary)
    with (BASE/'coverage.csv').open('w',newline='')as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)
    (BASE/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (BASE/'hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
if __name__=='__main__':run()
