from pathlib import Path as P
from types import SimpleNamespace as S
import importlib.util,json,sys
import numpy as np
from PIL import Image
import pytest,torch
import teleion_motion as tl
from teleion_motion import temporal as t
from teleion_motion.clock import fixed,times
from fractions import Fraction as Q
torch.set_num_threads(1)
classes=tl.NODE_CLASS_MAPPINGS

def call(which,*args):return classes[which]().render(*args)
@pytest.fixture(scope='module')
def chart():return call('TLCalibration',12,160,96)

def test_maps():
    assert set(classes)==set(tl.NODE_DISPLAY_NAME_MAPPINGS)
    for key,cls in classes.items():
        assert cls.INPUT_TYPES()['required'] and cls.RETURN_TYPES and callable(getattr(cls,cls.FUNCTION))

def test_chart(chart):
    a,m,d,n,r=chart
    assert all(v.dtype==torch.float32 and v.min()>=0 and v.max()<=1 for v in chart)
    assert a.shape==n.shape==(12,96,160,3)
    assert m.shape==r.shape==d.shape==(12,96,160)
    assert torch.equal(a,call('TLCalibration',12,160,96)[0])

def test_sheet(chart):
    a=chart[0]
    assert torch.equal(a,call('TLSheetFrames',call('TLContactSheet',a,4)[0],4,3)[0])
    with pytest.raises(ValueError):call('TLContactSheet',a,5)
    with pytest.raises(ValueError):call('TLSheetFrames',a[:1],3,1)

def test_clock(chart):
    a=chart[0]
    dest,cuts,report=call('TLFrameClock',a,'30','24','6')
    r=json.loads(report)
    assert r['output_count']==10 and cuts=='5' and len(dest)==10
    assert torch.equal(dest,a[r['source_indices']])
    assert len(list(fixed(120,'30','24')))==96
    test=call('TLFrameClock',torch.ones(15,8,8,3),'30','24','8')
    assert len(test[0])==12 and test[1]=='7'
    with pytest.raises(ValueError):call('TLFrameClock',a,'24','30','')
    with pytest.raises(ValueError):list(times([0,0],3,1))
    assert [q.source_index for q in times([0,2],3,1)]==[0,0,1]

@pytest.mark.parametrize('v',['-1','7','2,','2.5','7 2','*,3'])
def test_cut_parse(v):
    with pytest.raises(ValueError):t.cut_list(v,7)

def test_reset(chart):
    a=chart[0];b=torch.flip(a,dims=[3])
    c,m=call('TLEditHistory',a,b,.35,'6')
    assert torch.equal(c[6],b[6]) and m[6].sum()==0 and m[5].sum()>0
    assert torch.equal(c[:6],call('TLEditHistory',a[:6],b[:6],.35,'')[0])
    assert torch.equal(c[6:],call('TLEditHistory',a[6:],b[6:],.35,'')[0])
    assert torch.equal(call('TLEditHistory',a,b,0,'')[0],b)
    with pytest.raises(ValueError):call('TLEditHistory',a,b[:-1],.4,'')

@pytest.mark.parametrize('kind',['screen','transport','fresh'])
def test_latent(chart,kind):
    a=chart[0]
    loader=call('TLShotNoise',a,kind,12345,.93,'6')[0]
    z={'samples':torch.zeros(len(a),4,12,20)}
    r=loader.generate_noise(z)
    assert torch.equal(r,loader.generate_noise(z))and r.shape==z['samples'].shape
    assert r.dtype==torch.float32 and not torch.equal(r[5],r[6])
    if kind=='screen':assert torch.equal(r[0],r[4])
    else:assert not torch.equal(r[0],r[4])
    first=call('TLShotNoise',a,'fresh',12345,0,'')[0].generate_noise(z)
    assert torch.equal(first[0],r[0])and torch.equal(first[6],r[6])
    assert .92<float(r.std())<1.08
    p,j=call('TLNoisePreview',loader,a,8)
    assert p.shape==a.shape and json.loads(j)['reused'][6]==0
    for shape in [(1,4,8,20),(12,4,1,24,32)]:
        with pytest.raises(ValueError):loader.generate_noise({'samples':torch.zeros(*shape)})
    with pytest.raises(ValueError):loader.generate_noise({**z,'batch_index':[0]*12})

def test_noise_bijection():
    rng=np.random.default_rng(54)
    for i in range(100):
        x,y=t.grid(32,57);u=rng.standard_normal(x.shape);v=rng.standard_normal(x.shape)
        a,b=t.unique_pairs(x+u,y+v,u>-.4)
        assert len(set(a))==len(a)==len(set(b)) and (b>=0).all()and (b<x.size).all()
    g=np.ones((5,64,72,3),'f')
    x,m=t.noise(g,(5,4,8,9),7,'transport',1,{0,3})
    assert np.array_equal(x[0],x[2])and np.array_equal(x[3],x[4]) and not np.array_equal(x[2],x[3])
    assert m[0].sum()==m[3].sum()==0
def test_footprints(chart):
    a,m,d,n,r=chart
    N,R,V=call('TLMicroSurface',n,r,3,.3)
    assert N.shape==(12,32,54,3)and R.shape==V.shape==N.shape[:3]
    assert torch.max(torch.abs(torch.linalg.norm(2*N-1,dim=-1)-1))<2e-6
    assert V.max()>.005 and R.min()>=0 and R.max()<=1
    neutral=torch.tensor([.5,.5,1]).expand_as(n)
    _,flat,var=call('TLMicroSurface',neutral,torch.full_like(r,.4),4,.3)
    assert var.max()==0 and (flat-.4).abs().max()<1e-5
    with pytest.raises(ValueError):call('TLMicroSurface',torch.full_like(n,.5),r,4,.2)
def test_weather(chart):
    a,m,z,n,r=chart
    val,trans=call('TLAtmosphere',a,z,70,.0,1,1,1,'white far')
    assert (a-val).abs().max()<1e-5 and (trans==1).all()
    a1,t1=call('TLAtmosphere',a,z,70,.017,.85,.90,.95,'white far')
    a2,t2=call('TLAtmosphere',a,1-z,70,.017,.85,.90,.95,'white near')
    assert (a1-a2).abs().max()<1e-6 and (t1-t2).abs().max()<1e-6
    assert torch.max(abs(t1-torch.exp(-70*.017*z)))<2e-6
def test_edge(chart):
    a,m,z,n,r=chart
    b,outer=call('TLEdgeBand',a,m,z,3,.85)
    assert torch.equal(a[outer==0],b[outer==0]) and outer.max()==1
    assert torch.equal(call('TLMaskView',outer)[0][:,:,:,0],outer)
@pytest.mark.parametrize('ctx,gap',[(1,1),(2,3),(5,7),(16,24)])
def test_bridge(ctx,gap):
    a=torch.arange(24).reshape(24,1,1,1).expand(-1,16,32,3).float()/24
    b=1-a
    seq,mask,w,h,n,keep=call('TLBridgeStrip',a,b,ctx,gap)
    assert (w,h)==(32,16) and (n-1)%4==0 and n>=keep and n-keep<4 and keep==2*ctx+gap
    assert torch.equal(seq[:ctx],a[-ctx:]) and torch.equal(seq[ctx+gap:keep],b[:ctx])
    assert mask.sum()==w*h*gap
    assert torch.equal(call('TLTrimPadding',seq,keep)[0],seq[:keep])
    if ctx==16:assert (n,keep)==(57,56)
def test_no_side_effects(chart):
    a=chart[0]
    before=torch.random.get_rng_state().clone();orig=a.clone()
    call('TLShotNoise',a,'transport',123,.92,'6')[0].generate_noise({'samples':torch.zeros(12,4,12,20)})
    assert torch.equal(a,orig)and torch.equal(before,torch.random.get_rng_state())
def host(monkeypatch,stop=None):
    # The host only. All sheet slicing, seed management and temporal processing use the shipped script.
    state=S(interrupted=False,stopping_generation=False,skipped=False)
    calls=[]
    def process(q):
        assert q.do_not_save_grid and q.do_not_save_samples and q.batch_size==q.n_iter==1
        calls.append(q.seed)
        if stop is not None and len(calls)==stop:state.interrupted=True
        return S(seed=q.seed,images=[q.init_images[0].copy()],info='mock')
    def processed(q,imgs,**kw):return S(images=imgs,**kw)
    modules=S(processing=S(process_images=process,Processed=processed,fix_seed=lambda p:None),shared=S(state=state),scripts=S(Script=object))
    monkeypatch.setitem(sys.modules,'modules',modules)
    monkeypatch.setitem(sys.modules,'gradio',S(Slider=lambda **kw:kw,Textbox=lambda **kw:kw,Checkbox=lambda **kw:kw,Dropdown=lambda **kw:kw))
    p=P(tl.__file__).resolve().parents[2]/'automatic1111/teleion_motion/scripts/teleion_contact_sheet.py'
    spec=importlib.util.spec_from_file_location('tl_a1111',p);ns=importlib.util.module_from_spec(spec);spec.loader.exec_module(ns)
    return ns.Script(),calls
def setup_sheet(chart):
    a=classes['TLContactSheet']().render(chart[0][:8],4)[0]
    im=Image.fromarray((a[0].numpy()*255).round().astype('u1'))
    return S(init_images=[im],height=96,width=160,seed=5682,prompt='original chart',negative_prompt='',batch_size=3,n_iter=2)
def test_automatic(monkeypatch,chart):
    script,calls=host(monkeypatch)
    assert script.show(True) and not script.show(False)and len(script.ui(True))==6
    p=setup_sheet(chart)
    x=script.run(p,4,2,'One per shot','4',.4,True)
    assert calls==[5682]*4+[5686]*4 and x.index_of_first_image==1 and len(x.images)==9
    assert x.images[0].tobytes()==p.init_images[0].tobytes()
    assert p.n_iter==2 and p.batch_size==3
    p.width=163
    with pytest.raises(ValueError):script.run(p,4,2,'One per shot','',0,True)
def test_automatic_stop(monkeypatch,chart):
    script,calls=host(monkeypatch,stop=4);p=setup_sheet(chart)
    o=script.run(p,4,2,'One per frame','',0,False)
    assert len(o.images)==3 and o.all_seeds==[5682,5683,5684]
    p.mask=object()
    with pytest.raises(ValueError):script.run(p,4,2,'One per frame','',0,False)
