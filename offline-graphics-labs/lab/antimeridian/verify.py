"""Read exported buffers, validate edge pairing, and compare projected areas. No network."""
from pathlib import Path
from math import log, tan, pi, radians, cos, fsum, sqrt
import struct, base64, json, hashlib, csv
from collections import Counter
import sys

root=Path(__file__).resolve().parent
def load(name):
    return json.loads((root/name).read_text())

def verify_ring(ring):
    assert ring[0]==ring[-1]
    for x,y in ring:
        assert abs(x)<=180 and abs(y)<85
    assert all(abs(b[0]-a[0])<180 for a,b in zip(ring,ring[1:]))
    coords=[(6378137*radians(x-ring[0][0]),6378137*log(tan(pi/4+radians(y)/2)))for x,y in ring]
    return fsum((a[0]+b[0])*(b[1]-a[1])/2 for a,b in zip(coords,coords[1:]))

def mesh(name):
    d=load('meshes/'+name+'.gltf')
    assert d['nodes'][0]['extras']['sourceId']==name
    assert d['asset']['version']=='2.0' and len(d['buffers'])==1
    binary=base64.b64decode(d['buffers'][0]['uri'].split(',')[1],validate=True)
    assert len(binary)==d['buffers'][0]['byteLength']
    def decode(index):
        a=d['accessors'][index];v=d['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and a['type']=='VEC3' and v['byteLength']==12*a['count']
        off=v['byteOffset']
        assert off%4==0 and off+v['byteLength']<=len(binary)
        triplets=list(struct.iter_unpack('<3f',binary[off:off+v['byteLength']]))
        if 'min'in a:
            assert list(map(min,zip(*triplets)))==a['min'] and list(map(max,zip(*triplets)))==a['max']
        return triplets
    faces=[];edges=Counter();tri=0;roof=0
    for primitive in d['meshes'][0]['primitives']:
        pos=decode(primitive['attributes']['POSITION']);norm=decode(primitive['attributes']['NORMAL'])
        assert len(pos)==len(norm)and len(pos)%3==0
        for j in range(0,len(pos),3):
            tri+=1
            a,b,c=pos[j:j+3];d1=[b[i]-a[i] for i in range(3)];d2=[c[i]-a[i]for i in range(3)]
            vector=tuple(d1[(k+1)%3]*d2[(k+2)%3]-d1[(k+2)%3]*d2[(k+1)%3] for k in range(3))
            length=sqrt(sum(v*v for v in vector))
            assert length>0
            assert all(sum(t*q for t,q in zip(vector,l))/length>.999999 for l in norm[j:j+3])
            if vector[1]>0:roof+=length*.5
            for start,end in ((a,b),(b,c),(c,a)):edges[(start,end)]+=1
            faces.append((a,b,c))
    assert all(n==1 and edges[(w,v)]==1 for (v,w),n in edges.items())
    return tri,roof,edges

def check():
    stats=list(csv.DictReader((root/'solids.csv').open()))
    figures=list(csv.DictReader((root/'measurements.csv').open()))
    features=load('correct.geojson')['features']
    checked=[]
    for f,s,a in zip(features,stats,figures,strict=True):
        assert f['id']==s['id']==a['id']
        geom=f['geometry'];polys=geom['coordinates']if geom['type']=='MultiPolygon'else [geom['coordinates']]
        area=0
        for rings in polys:
            for k,ring in enumerate(rings):
                v=verify_ring(ring)
                assert (v>0)==(k==0)
                area+=v
        assert abs(area-float(a['split_area_m2']))<.005
        assert abs(area/float(a['reference_area_m2'])-1)<.01
        count,surface,edges=mesh(f['id'])
        assert count==int(s['joined_triangles']) and len(edges)==2*int(s['paired_edges'])
        scale=cos(radians(f['properties']['center'][1]))
        assert abs(area*scale**2/surface-1)<1e-6
        assert abs(surface-float(s['roof_area_local_m2']))<.05
        assert int(s['wall_faces_suppressed'])==2*int(a['interior_pairs'])
        checked.append(dict(name=f['id'],triangles=count,edges=len(edges)//2,roof=round(surface,5)))
    assert len(checked)==8 and sum(c['triangles']for c in checked)==208
    print('Eight decoded glTF files match their split footprints. 208 triangles, all edge directions paired.')
    print('Controls and crossings agree with independent area calculations.')
    return checked
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable checks')
    check()
    if '--delivered' in sys.argv:
        records=load('schema-audit.json')['results']
        names={x['name']for x in records}
        assert names=={f'B{i}.gltf'for i in range(1,9)}and len(records)==8
        for r in records:
            b=(root/'meshes'/r['name']).read_bytes()
            assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],r['name']
        print('All eight source checksums match the delivered models.')
