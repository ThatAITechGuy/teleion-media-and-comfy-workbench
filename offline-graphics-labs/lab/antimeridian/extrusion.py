"""Produce small Y-up glTF fixtures and a local viewer mesh from the eight GeoJSON examples."""
from pathlib import Path
from collections import Counter
from base64 import b64encode
import math
import json
import csv
import struct
import shapely
from shapely.geometry import shape
from split_test import merc, pieces, EPS

ROOT=Path(__file__).resolve().parent
FOLDER=ROOT/'meshes'
FOLDER.mkdir(exist_ok=True)


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))


def cross(a,b):
    x,y,z=a;u,v,w=b
    return (y*w-z*v,z*u-x*w,x*v-y*u)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def normal(pts):
    n=cross(sub(pts[1],pts[0]),sub(pts[2],pts[0]))
    length=math.sqrt(dot(n,n))
    assert length>1e-6
    return tuple(x/length for x in n)


def surface(feature):
    """Construct in (east, height, south). Match opposite boundary segments of this feature only."""
    lng,lat=feature['properties']['center']
    H=feature['properties']['height_m']
    mx,my=merc(lng,lat);c=math.cos(math.radians(lat))
    def project(p,h):
        a,b=p;x,y=merc(a+360*round((lng-a)/360),b)
        return (round((x-mx)*c,6),float(h),round((my-y)*c,6))
    parts=pieces(shape(feature['geometry']))
    triangles=[];edges=[];area=0.
    strips=Counter()
    for number,poly in enumerate(parts):
        side=-1 if poly.centroid.x>0 else 1
        if len(parts)==1:side=0
        for t in shapely.constrained_delaunay_triangles(poly).geoms:
            ring=list(t.exterior.coords)[:-1]
            top=[project(pt,H)for pt in ring]
            if normal(top)[1]<0:top.reverse()
            area+=abs(cross(sub(top[1],top[0]),sub(top[2],top[0]))[1])/2.
            floor=[(x,0.,z)for x,y,z in top[::-1]]
            triangles.extend([dict(tag='roof',side=side,part=number,v=top),
                              dict(tag='base',side=side,part=number,v=floor)])
        for ring in [poly.exterior,*poly.interiors]:
            coords=list(ring.coords)
            for a,b in zip(coords,coords[1:]):
                seam=abs(abs(a[0])-180)<EPS and abs(a[0]-b[0])<EPS
                if seam:strips[(a[0],round(a[1],10),round(b[1],10))]+=1
                edges.append((a,b,number,side,seam))
    walls=0
    for a,b,number,side,at_edge in edges:
        terminal=at_edge and strips[(-a[0],round(b[1],10),round(a[1],10))]>0
        t='cut'if terminal else'wall'
        walls+=bool(terminal)
        corners=[project(a,0),project(b,0),project(b,H),project(a,H)]
        for m in (1,2):
            triangles.append(dict(tag=t,side=side,part=number,v=[corners[0],corners[m],corners[m+1]]))
    # Match endpoints and directions after joining in a common coordinate frame.
    used=Counter();volume=0.
    for triangle in triangles:
        if triangle['tag']=='cut':continue
        a,b,cpt=triangle['v']
        volume+=dot(a,cross(b,cpt))/6
        for x,y in [(a,b),(b,cpt),(cpt,a)]:used[(x,y)]+=1
    assert all(cnt==1 and used[(q,p)]==1 for (p,q),cnt in used.items())
    assert abs(volume-area*H)<.00001
    return triangles,dict(id=feature['id'],parts=len(parts),wall_faces_suppressed=walls,
            roof_area_local_m2=round(area,4),height_m=H,volume_local_m3=round(volume,3),
            joined_triangles=sum(t['tag']!='cut'for t in triangles),paired_edges=len(used)//2)


def export(feature,triangles):
    source=feature['properties'];name=source['label']
    material={'roof':(0.47,0.77,0.60,1.),'base':(.09,.17,.2,1.),'wall':(.14,.39,.34,1.)}
    payload=bytearray();views=[];acc=[];primitives=[];materials=[]
    def attach(x,position=False):
        start=len(payload)
        values=[n for entry in x for n in entry]
        payload.extend(struct.pack('<'+'f'*len(values),*values))
        views.append(dict(buffer=0,byteOffset=start,byteLength=len(payload)-start,target=34962))
        obj=dict(bufferView=len(views)-1,componentType=5126,type='VEC3',count=len(x))
        if position:
            actual=struct.unpack_from('<'+'f'*len(values),payload,start)
            obj.update(min=[min(actual[i::3])for i in range(3)],max=[max(actual[i::3])for i in range(3)])
        acc.append(obj)
        return len(acc)-1
    for tag,col in material.items():
        pts=[r['v']for r in triangles if r['tag']==tag]
        normals=[normal(v)for v in pts for _ in range(3)]
        pos=[p for t in pts for p in t]
        primitives.append(dict(material=len(materials),attributes=dict(POSITION=attach(pos,True),NORMAL=attach(normals))))
        materials.append(dict(name=tag,pbrMetallicRoughness=dict(baseColorFactor=col,roughnessFactor=.77,metallicFactor=0.)))
    gltf=dict(asset=dict(version='2.0',generator='Teleion antimeridian test'),scene=0,
        scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name=name,extras=dict(sourceId=feature['id'],center=source['center'],synthetic=True))],
        meshes=[dict(primitives=primitives)],accessors=acc,bufferViews=views,materials=materials,
        buffers=[dict(byteLength=len(payload),uri='data:application/octet-stream;base64,'+b64encode(payload).decode())])
    (FOLDER/(feature['id']+'.gltf')).write_text(json.dumps(gltf,separators=(',',':'))+'\n')


def run():
    features=json.loads((ROOT/'correct.geojson').read_text())['features']
    logs=[];objects=[]
    for f in features:
        mesh,stats=surface(f)
        logs.append(stats);objects.append(mesh)
        export(f,mesh)
        print(stats['id'],stats['parts'],stats['joined_triangles'],stats['paired_edges'],stats['wall_faces_suppressed'])
    assert sum(r['wall_faces_suppressed']for r in logs)==14
    with (ROOT/'solids.csv').open('w',newline='')as fp:
        w=csv.DictWriter(fp,fieldnames=logs[0],lineterminator='\n')
        w.writeheader();w.writerows(logs)
    (ROOT/'render-data.json').write_text(json.dumps(objects,separators=(',',':')))


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable validation assertions')
    run()
