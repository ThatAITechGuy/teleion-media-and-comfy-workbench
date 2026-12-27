"""Build and inspect a small synthetic glTF 2.0 normal-map fixture."""
import base64
import csv
from hashlib import sha256
from io import BytesIO
import json
from math import radians, sin, cos, pi
from pathlib import Path
import struct

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
TEX = 128
N = np.array([0.,0.,1.])
def unit(vec):
    return vec / np.linalg.norm(vec,axis=-1,keepdims=True)

def texture():
    y,x=np.mgrid[:TEX,:TEX]
    u,v=(x+.5)/TEX,(y+.5)/TEX
    # Analytic slope of a repeating ribbed relief.
    a,b,c=8*pi*u,10*pi*v,6*pi*v
    du=.019*8*pi*np.cos(a)*np.sin(b)+.012*4*pi*np.cos(4*pi*(u+v))
    dv=.019*10*pi*np.sin(a)*np.cos(b)-.014*6*pi*np.sin(c)+.012*4*pi*np.cos(4*pi*(u+v))
    n=unit(np.stack([-du,-dv,np.ones_like(u)],axis=-1))
    s=BytesIO()
    Image.fromarray(np.floor((n*.5+.5)*255+.5).astype(np.uint8)).save(s,format='PNG')
    return s.getvalue()

def export(name, mirrored=True, stored=True):
    xyz=[];uv=[];tangent=[];tri=[]
    for k in (0,1):
        flip=k and mirrored
        for x,y in [(0,0),(1,0),(1,1),(0,1)]:
            xyz.append((x+k-1,y-.5,0))
            uv.append((1-x if flip else x,y))
            tangent.append((-1,0,0,-1)if flip else(1,0,0,1))
        tri.extend(4*k+i for i in (0,1,2,0,2,3))
    payload=bytearray();views=[];access=[]
    def append(data,shape,indices=False):
        arr=np.asarray(data,dtype='<u2'if indices else'<f4')
        while len(payload)%4:payload.append(0)
        size=len(payload)
        payload.extend(arr.tobytes())
        views.append(dict(buffer=0,byteLength=arr.nbytes,byteOffset=size,target=34963 if indices else 34962))
        info=dict(bufferView=len(views)-1,componentType=5123 if indices else 5126,type=shape,count=len(data))
        if not size:
            info['min']=arr.min(0).tolist()
            info['max']=arr.max(0).tolist()
        access.append(info)
        return len(views)-1
    attrs=dict(POSITION=append(xyz,'VEC3'),NORMAL=append([N]*8,'VEC3'),TEXCOORD_0=append(uv,'VEC2'))
    if stored:attrs['TANGENT']=append(tangent,'VEC4')
    indices=append(tri,'SCALAR',True)
    uri=lambda b,m:'data:'+m+';base64,'+base64.b64encode(b).decode()
    asset=dict(asset=dict(version='2.0',generator='Teleion mirrored chart study'),scene=0,
        scenes=[dict(nodes=[0])],nodes=[dict(mesh=0)],
        meshes=[dict(primitives=[dict(attributes=attrs,indices=indices,material=0)])],
        buffers=[dict(uri=uri(payload,'application/octet-stream'),byteLength=len(payload))],
        accessors=access,bufferViews=views,
        samplers=[dict(magFilter=9728,minFilter=9728,wrapS=33071,wrapT=33071)],
        textures=[dict(source=0,sampler=0)],
        images=[dict(uri=uri(texture(),'image/png'))],
        materials=[dict(normalTexture=dict(index=0),pbrMetallicRoughness=dict(
            baseColorFactor=[.36,.62,.55,1.0],metallicFactor=0,roughnessFactor=.57))])
    (HERE/name).write_text(json.dumps(asset,separators=(',',':'))+'\n')

def decode(name):
    j=json.loads((HERE/name).read_text())
    get=lambda s:base64.b64decode(s.split(',',1)[1],validate=True)
    bin=get(j['buffers'][0]['uri'])
    assert len(bin)==j['buffers'][0]['byteLength']
    def array(i):
        ac=j['accessors'][i]
        b=j['bufferViews'][ac['bufferView']]
        off,n=b['byteOffset'],b['byteLength']
        assert off%4==0 and off+n<=len(bin)
        dtype={5123:'<u2',5126:'<f4'}[ac['componentType']]
        return np.frombuffer(bin[off:off+n],dtype=dtype).reshape(ac['count'],-1)
    pr=j['meshes'][0]['primitives'][0]
    mesh={key:array(index).astype(np.float64)for key,index in pr['attributes'].items()}
    mesh['tri']=array(pr['indices']).reshape(-1,3)
    with Image.open(BytesIO(get(j['images'][0]['uri'])))as im:
        assert im.size==(128,128) and im.mode=='RGB'
        mesh['map']=unit(np.asarray(im,dtype=float)/127.5-1)
    return mesh

def frame(mesh,face):
    a,b,c=mesh['POSITION'][face]
    uv=mesh['TEXCOORD_0'][face]
    jac=np.stack((uv[1]-uv[0],uv[2]-uv[0]))
    normal=unit(np.cross(b-a,c-a))
    assert np.allclose(normal,N) and abs(np.linalg.det(jac))>.9
    tangent,v=np.linalg.solve(jac,np.stack((b-a,c-a)))
    tangent=unit(tangent-normal*np.dot(tangent,normal))
    w=1 if np.dot(np.cross(normal,tangent),v)>0 else -1
    return tangent,w,normal

def evaluate(authored, fresh, label):
    for key in ('POSITION','TEXCOORD_0','tri','map','NORMAL'):
        assert np.array_equal(authored[key],fresh[key])
    assert 'TANGENT' not in fresh
    cache=[]
    for face in fresh['tri']:
        t,w,n=frame(fresh,face)
        expected=authored['TANGENT'][face]
        assert np.allclose(expected,np.r_[t,w])
        cache.append((t,w,n))
    light=radians(35)
    lights=np.array([(cos(light)*cos(k*pi/12),cos(light)*sin(k*pi/12),sin(light))for k in range(24)])
    rows=[]
    for j in range(10):
        for i in range(10):
            x,y=[int((v+.5)*TEX/10)for v in (i,j)]
            u,v=(x+.5)/TEX,(y+.5)/TEX
            q=authored['map'][y,x]
            for side in (0,1):
                s=1-u if side and label=='mirrored' else u
                f=side*2+int(v>s)
                base=authored['TANGENT'][authored['tri'][f,0]]
                t,w,n=cache[f]
                def orient(t,w):
                    return unit(q[0]*t+q[1]*np.cross(n,t)*w+q[2]*n)
                a=orient(base[:3],base[3])
                for variant,sign in [('regenerated',w),('sign_lost',1)]:
                    b=orient(t,sign)
                    delta=np.degrees(np.arccos(np.clip(np.dot(a,b),-1.,1.)))
                    err=np.abs(np.maximum(lights@a,0)-np.maximum(lights@b,0)).max()
                    rows.append(dict(layout=label,pair=j*10+i,side=side,method=variant,x=x,y=y,
                        angular_deg=round(float(delta),6),max_diffuse_delta=round(float(err),8)))
    return rows

def run():
    rows=[];names=[]
    (HERE/'Normal.png').write_bytes(texture())
    for label in ['mirrored','control']:
        one=label+'-authored.gltf';two=label+'-derive.gltf'
        export(one,label=='mirrored');export(two,label=='mirrored',False)
        names+=[one,two]
        rows+=evaluate(decode(one),decode(two),label)
    with (HERE/'errors.csv').open('w',newline='')as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)
    table=[]
    for label in ['mirrored','control']:
        for method in ['regenerated','sign_lost']:
            s=[r for r in rows if r['layout']==label and r['method']==method]
            failures={r['pair']for r in s if r['angular_deg']>2}
            assert len(s)==200
            if label=='control' or method=='regenerated':assert not failures
            else:assert len(failures)>5
            tab=dict(layout=label,mode=method,pairs=100,over_two_deg=len(failures),
                     maximum_degrees=max(r['angular_deg'] for r in s),
                     largest_light_difference=max(r['max_diffuse_delta']for r in s))
            table.append(tab);print(tab,flush=True)
    manifest={name:sha256((HERE/name).read_bytes()).hexdigest() for name in names+['errors.csv','Normal.png']}
    (HERE/'results.json').write_text(json.dumps(dict(tests=table,files=manifest),indent=2)+'\n')

if __name__=='__main__':run()
