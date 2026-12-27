"""Independent height-tile client and localhost byte-count experiment. No remote requests."""
from collections import namedtuple
from hashlib import sha256
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from threading import Thread
import math, functools, json, csv, struct, os, sys
from PIL import Image
import numpy as np
base=Path(__file__).resolve().parent
get=lambda p:json.loads(Path(p).read_text())
PIN='ddb10850e2a485ffab5a989cd7c142baad3cb90ac2a343a148616275730c19df'
TOP=375
LEFT=180
WIDTH=513
CENTRE=256
MAXDEPTH=4
S=32
SIZE=2178
FRAMES=240
FOCAL=450/math.tan(math.radians(27))
stations=[]
N=namedtuple('N','level i j x y span stride samples error raw bottom top')
def position(x,y):
    return (-117+(x+LEFT)/800,52-(y+TOP)/1200)
def spacing():
    lat=math.radians(position(256,256)[1])
    e2=6.6943799901413165e-3
    q=1-e2*math.sin(lat)**2
    return (math.radians(1/800)*6378137/math.sqrt(q)*math.cos(lat),
            math.radians(1/1200)*6378137*(1-e2)/(q**1.5))
DX,DY=spacing()
def read():
    filename=Path(sys.argv[1]) if len(sys.argv)>1 else base.parents[1]/get(base/'retrieved.json')['file']
    assert sha256(filename.read_bytes()).hexdigest()==PIN
    with Image.open(filename)as im:
        assert im.mode=='F' and im.size==(800,1200)
        t=im.tag_v2
        assert np.allclose(t[33550][:2],[1/800,1/1200])
        assert t[33922]==(0,0,0,-117,52,0)
        keys=t[34735]
        geokeys={keys[i]:keys[i+3] for i in range(4,len(keys),4)}
        assert geokeys[1025]==2 and geokeys[2048]==4326
        region=np.asarray(im,dtype=np.float64)[TOP:TOP+513,LEFT:LEFT+513]
    assert region.shape==(513,513) and 0<region.min()<=region.max()<6553
    quant=np.rint(10*region).astype('<u2')
    assert abs(region-quant.astype(float)/10).max()<=.050001
    return quant
def children(h):
    l,i,j=h
    if l==MAXDEPTH:return []
    return [(l+1,i*2+u,j*2+v) for v in (0,1)for u in (0,1)]
@functools.cache
def interp_grid(k):
    p=np.arange(32*k+1)/k
    i=np.minimum(p.astype(int),31)
    return i,p-i
def residual(z,coarse,k):
    if k==1:return 0
    i,x=interp_grid(k)
    y=x[:,None]
    a=coarse[i[:,None],i]
    b=coarse[i[:,None],i+1]
    c=coarse[i[:,None]+1,i]
    d=coarse[i[:,None]+1,i+1]
    tri=np.where(y<=x,a*(1-x)+b*(x-y)+d*y,a*(1-y)+c*(y-x)+d*x)
    return float(np.max(np.abs(z-tri)))/10
def tree(z):
    nodes={}
    for level in reversed(range(5)):
        stride=16>>level;span=32*stride
        for j in range(1<<level):
            for i in range(1<<level):
                x=i*span;y=j*span;key=(level,i,j)
                fine=z[y:y+span+1,x:x+span+1]
                arr=fine[::stride,::stride].copy(order='C')
                assert arr.shape==(33,33) and arr.nbytes==SIZE
                raw=residual(fine,arr,stride)
                error=max([raw]+[nodes[c].error for c in children(key)])
                nodes[key]=N(level,i,j,x,y,span,stride,arr,error,raw,float(fine.min())/10,float(fine.max())/10)
    assert len(nodes)==341
    return nodes
def markers(z):
    points=[]
    for r in range(2):
        for c in range(5):
            x=196+24*c;y=208+48*r
            a=z[y:y+48,x:x+24]
            v,u=np.unravel_index(np.argmax(a),a.shape)
            xx=x+int(u);yy=y+int(v)
            lng,lat=position(xx,yy)
            points.append(dict(name=chr(65+len(points)),x=xx,y=yy,elevation_m=int(z[yy,xx])/10,latitude=round(lat,7),longitude=round(lng,7)))
    return points
def interpolate(n,p,samples):
    u=(p['x']-n.x)/n.stride;v=(p['y']-n.y)/n.stride
    i=min(int(u),31);j=min(int(v),31)
    assert 0<=u<=32 and 0<=v<=32
    a,b,c,d=map(int,(samples[j,i],samples[j,i+1],samples[j+1,i],samples[j+1,i+1]))
    x=u-i;y=v-j
    if y<=x:r=a+(b-a)*x+(d-b)*y
    else:r=a+(c-a)*y+(d-c)*x
    return r/10
def estimate(n,alt):
    dx=max(0,n.x-256,256-n.x-n.span)*DX
    dy=max(0,n.y-256,256-n.y-n.span)*DY
    return n.error*FOCAL/math.sqrt(dx*dx+dy*dy+(alt-n.top)**2)
def frame_height(index):
    return 96000*(14500/96000)**(index/(FRAMES-1))
def name(k):return '/height/'+'_'.join(map(str,k))
def run(nodes,sites,port,threshold,cap,run_id):
    # Every invocation has a new connection and an empty cache.
    conn=HTTPConnection('127.0.0.1',port,timeout=18)
    cache={};active=set();frames=[];events=[];total=0
    def receive(k,at):
        nonlocal total
        assert k not in cache
        conn.request('GET',name(k),headers={'Cache-Control':'no-cache'})
        r=conn.getresponse();data=r.read()
        assert r.status==200 and len(data)==SIZE
        arr=np.frombuffer(data,dtype='<u2').reshape((33,33))
        assert np.array_equal(nodes[k].samples,arr)
        total+=len(data);cache[k]=arr
        events.append([at,*k])
    for index in range(FRAMES):
        quota=cap or 1000
        alt=frame_height(index)
        if index==0:
            receive((0,0,0),0)
            active.add((0,0,0));quota-=1
        while quota>=4:
            choice=min(((-estimate(nodes[k],alt),k)for k in active if k[0]<MAXDEPTH),default=None)
            if not choice or -choice[0]<threshold:break
            k=choice[1];child=children(k)
            for v in child:receive(v,index)
            active.remove(k);active.update(child);quota-=4
        assert sum(nodes[k].span**2 for k in active)==512**2
        ready=0;levels=[];residuals=[]
        for i,p in enumerate(sites):
            candidates=[(l,p['x']//(512>>l),p['y']//(512>>l))for l in range(5)]
            keys=[k for k in candidates if k in active]
            assert len(keys)==1
            key=keys[0];n=nodes[key]
            val=interpolate(n,p,cache[key])
            error=abs(p['elevation_m']-val)
            assert error<=n.raw+1e-7
            pixel=FOCAL/(alt-p['elevation_m'])
            x=800+(p['x']-CENTRE)*DX*pixel;y=450+(p['y']-CENTRE)*DY*pixel
            inside=0<=x<1600 and 0<=y<900
            assert inside
            if inside and error<=12:ready|=1<<i
            levels.append(n.level);residuals.append(round(error,4))
        frames.append(dict(frame=index,altitude=round(alt,2),requests=len(cache),bytes=total,active=len(active),mask=ready,level=levels,error=residuals))
    conn.close()
    ids=[]
    for ix,p in enumerate(sites):
        indices=[f['frame']for f in frames if (f['mask']>>ix)&1]
        last_bad=max((f['frame'] for f in frames if not (f['mask']>>ix)&1),default=-1)
        ids.append(dict(name=p['name'],first=min(indices,default=None),ready_frames=len(indices),sustained=(last_bad+1 if last_bad+1<FRAMES else None),last_error=frames[-1]['error'][ix]))
    return dict(tiles=len(cache),total_bytes=total,points=ids,frames=frames,events=events)
def export(name,rows):
    with (base/name).open('w',encoding='utf-8',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def main():
    z=read();nodes=tree(z);sites=markers(z)
    print('metres per sample',DX,DY,'range',z.min()/10,z.max()/10,'root error',nodes[(0,0,0)].error,flush=True)
    for p in sites:print(p['name'],p['x'],p['y'],p['elevation_m'],flush=True)
    content={name(k):n.samples.tobytes() for k,n in nodes.items()}
    class Handler(BaseHTTPRequestHandler):
        protocol_version='HTTP/1.1'
        def log_message(self,*args):pass
        def do_GET(self):
            body=content.get(self.path)
            if body is None:self.send_error(404);return
            self.send_response(200)
            self.send_header('Content-Type','application/octet-stream')
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store')
            self.end_headers();self.wfile.write(body)
    server=HTTPServer(('127.0.0.1',0),Handler)
    thread=Thread(target=server.serve_forever,daemon=True);thread.start()
    runs={};table=[]
    try:
        for trial in range(1,4):
            for cap in (0,4):
                for threshold in ((16,8)if trial%2 else (8,16)):
                    key=f'{threshold}-{cap}'
                    row=run(nodes,sites,server.server_port,threshold,cap,trial)
                    assert key not in runs or runs[key]==row
                    runs[key]=row
                    print(trial,key,row['tiles'],row['total_bytes'],[v['first']for v in row['points']],flush=True)
                    table.append(dict(trial=trial,threshold_px=threshold,cap=cap or 'all',tiles=row['tiles'],payload_bytes=row['total_bytes'],
                        **{v['name']:v['first'] for v in row['points']}))
    finally:
        server.shutdown();server.server_close();thread.join(timeout=3)
    export('runs.csv',table);export('points.csv',sites)
    export('bounds.csv',[dict(level=k[0],i=k[1],j=k[2],error_m=round(n.error,5),raw_m=round(n.raw,5),min_m=n.bottom,max_m=n.top)for k,n in sorted(nodes.items())])
    out=dict(dx=DX,dy=DY,tile_bytes=SIZE,origin=position(0,0),bottom_right=position(512,512),elev_min=int(z.min())/10,elev_max=int(z.max())/10,sites=sites,trials=runs)
    (base/'timeline.json').write_text(json.dumps(out,separators=(',',':')))
    (base/'region.u16').write_bytes(z.tobytes())
if __name__=='__main__':main()
