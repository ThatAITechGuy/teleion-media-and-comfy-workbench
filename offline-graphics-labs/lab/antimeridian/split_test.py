"""Small, explicitly scoped GeoJSON experiment on synthetic coordinates."""
from pathlib import Path
from math import sin, cos, radians, asinh, tan, floor, hypot, fsum
from collections import Counter
import json, csv
from shapely import box, Polygon, MultiPolygon, orient_polygons, get_parts, union_all
from shapely.geometry import mapping, shape
from shapely.affinity import translate
import shapely

OUT=Path(__file__).resolve().parent
RADIUS=6378137.
EPS=1e-10

def square(x,y,u,v):
    return [(x,y),(u,y),(u,v),(x,v)]

def rotated(angle,points):
    a=radians(angle)
    return [(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a))for x,y in points]

def shapes():
    # Offsets are in ten-thousandths of a degree.
    definitions=[
        ('Storehouse',180,0,19,[square(-7,-4,7,4)]),
        ('Tilted shed',180,-16.8,27,[rotated(27,square(-9,-3,9,3))]),
        ('Courtyard',180,19.1,31,[square(-11,-9,11,9),square(-4,-4,4,4)]),
        ('Three wings',180,-43.5,20,[[(-10,-9),(9,-9),(9,-4),(-3,-4),(-3,4),(9,4),(9,9),(-10,9)]]),
        ('Northern hall',180,64,23,[[(-14,-8),(11,-5),(8,8),(-14,6)],square(-11,-3,-6,2)]),
        ('Ordinary',72,30,22,[square(-9,-8,10,7)]),
        ('Touch west',180,4,13,[square(-8,-6,0,4)]),
        ('Touch east',-180,8,17,[square(0,-3,11,3)])]
    for i,(name,lng,lat,height,rings)in enumerate(definitions):
        yield dict(id=f'B{i+1}',label=name,center=[lng,lat],height_m=height,control=i>=5,
                   rings=[[(round(lng+x/10000,10),round(lat+y/10000,10))for x,y in ring]for ring in rings])

def clamp(lon):
    while lon>180:lon-=360
    while lon< -180:lon+=360
    return lon

def unwrap(ring,center=None):
    pts=[]
    for lon,lat in ring:
        if not (-180<=lon<=180 and abs(lat)<85):
            raise ValueError("Only small nonpolar fixtures are supported")
        if pts:lon+=360*round((pts[-1][0]-lon)/360)
        if pts and abs(pts[-1][0]-lon)>=180:raise ValueError('Ambiguous edge')
        pts.append((lon,lat))
    if abs(pts[0][0]-pts[-1][0])>=180:raise ValueError('Open or ambiguous closure')
    if center is not None:
        shift=360*round((center-pts[0][0])/360)
        pts=[(a+shift,b)for a,b in pts]
    return pts

def pieces(poly):
    if poly.is_empty:return []
    if poly.geom_type=='Polygon':return [poly]
    if poly.geom_type not in ('MultiPolygon','GeometryCollection'):return []
    return [p for a in get_parts(poly)for p in pieces(a)]

def cut(rings):
    outer=unwrap(rings[0])
    mid=sum(x for x,_ in outer)/len(outer)
    source=Polygon(outer,[unwrap(r,mid)for r in rings[1:]])
    if not source.is_valid or source.area<=0 or source.bounds[2]-source.bounds[0]>=180:raise ValueError('Unsupported shape')
    bounds=source.bounds
    acc=[]
    for offset in range(floor((bounds[0]+180)/360),floor((bounds[2]+180)/360)+1):
        strip=box(-180+360*offset,-90,180+360*offset,90)
        for part in pieces(source.intersection(strip)):
            if part.area>0:acc.append(translate(part,xoff=-offset*360))
    acc=[orient_polygons(piece)for piece in acc]
    acc.sort(key=lambda x:x.bounds)
    assert acc
    return acc[0] if len(acc)==1 else MultiPolygon(acc)

def merc(lon,lat):
    return RADIUS*radians(lon),RADIUS*asinh(tan(radians(lat)))

def metrics(ring):
    pts=list(ring.coords)
    xy=[merc(*q)for q in pts]
    a,b=xy[0]
    area=abs(.5*fsum((x-a)*(v-b)-(u-a)*(y-b) for (x,y),(u,v)in zip(xy,xy[1:])))
    edge=max(hypot(x-u,y-v)for (x,y),(u,v)in zip(xy,xy[1:]))
    jump=max(abs(x-u)for (x,y),(u,v)in zip(pts,pts[1:]))
    return area,edge,jump

def measure(geom):
    total=0;edge=0;jump=0
    for part in pieces(geom):
        for j,ring in enumerate([part.exterior,*part.interiors]):
            a,b,c=metrics(ring)
            total+=a if j==0 else -a;edge=max(b,edge);jump=max(c,jump)
    return abs(total),edge,jump

def crossings(geom):
    borders={1:Counter(),-1:Counter()}
    for part in pieces(geom):
        for ring in [part.exterior,*part.interiors]:
            for (x,y),(u,v) in zip(ring.coords,ring.coords[1:]):
                if abs(x-u)<EPS and abs(abs(x)-180)<EPS:
                    borders[1 if x>0 else -1][(round(y,10),round(v,10))]+=1
    total=sum(sum(q.values())for q in borders.values())
    shared=sum(min(n,borders[-1][(b,a)])for (a,b),n in borders[1].items())
    return total,shared

def reunite(geom,center):
    return union_all([translate(p,xoff=360*round((center-p.centroid.x)/360))for p in pieces(geom)])

def run():
    results=[];output=[];wrong=[];examples=[];permutations=0
    for example in shapes():
        rings=example.pop('rings')
        original=orient_polygons(Polygon(rings[0],rings[1:]))
        wrapped=[[(clamp(x),y)for x,y in group]for group in rings]
        naive=Polygon(wrapped[0],wrapped[1:])
        split=shape(json.loads(json.dumps(mapping(cut(wrapped)))))
        clean=reunite(split,example['center'][0])
        assert original.is_valid and split.is_valid
        assert all(p.exterior.is_ccw and all(not r.is_ccw for r in p.interiors)for p in pieces(split))
        assert all(-180<=p.bounds[0]<=p.bounds[2]<=180 for p in pieces(split))
        assert clean.symmetric_difference(original).area/original.area<1e-8
        assert len(clean.interiors)==len(original.interiors)
        ra,rm,rj=measure(original);na,nm,nj=measure(naive);sa,sm,sj=measure(split)
        seams,shared=crossings(split)
        expected=0 if example['control']else 2 if example['id'] in ['B3','B4']else 1
        assert shared==expected
        if example['id']in ['B7','B8']:assert seams==1 and shared==0
        if example['control']:assert nj<180 and len(pieces(split))==1
        else:assert nj>359 and len(pieces(split))>=2
        assert sj<180 and abs(sa/ra-1)<.01
        # Rotate all starting positions and ring windings, including a hole whose
        # first vertex is across the seam from the starting exterior vertex.
        for reverse in [False,True]:
            for turn in range(len(wrapped[0])):
                for hole_move in range(len(wrapped[1])if len(wrapped)>1 else 1):
                    trial=[]
                    for i,ring in enumerate(wrapped):
                        seq=ring[::-1] if reverse else ring
                        k=hole_move if i else turn
                        trial.append(seq[k:]+seq[:k])
                    joined=reunite(cut(trial),example['center'][0])
                    assert joined.symmetric_difference(original).area/original.area<1e-8
                    permutations+=1
        lo,south,hi,north=original.bounds
        bbox=[clamp(lo),south,clamp(hi),north]
        assert (bbox[0]>bbox[2])!=example['control']
        results.append(dict(**{k:v for k,v in example.items()if k!='center'},parts=len(pieces(split)),
             interior_rings=sum(len(x.interiors)for x in pieces(split)),rejoined_holes=len(clean.interiors),
             reference_area_m2=round(ra,5),naive_area_m2=round(na,5),split_area_m2=round(sa,5),
             naive_error_pct=round(abs(na/ra-1)*100,8),split_error_pct=round(abs(sa/ra-1)*100,8),
             naive_longest_edge_m=round(nm,4),split_longest_edge_m=round(sm,4),
             naive_jump_deg=round(nj,10),split_jump_deg=round(sj,10),
             border_segments=seams,interior_pairs=shared,real_border_segments=seams-2*shared))
        feature=dict(type='Feature',id=example['id'],properties=example)
        output.append(dict(**feature,bbox=bbox,geometry=mapping(split)))
        wrong.append(dict(**feature,geometry=mapping(naive)))
        examples.append(dict(id=example['id'],reference=mapping(original),wrapped=mapping(naive),cut=mapping(split),bbox=bbox,stats=results[-1],center=example['center']))
    assert len(output)==8 and sum(x['parts']for x in results[:5])==11
    for f,data in [('correct.geojson',dict(type='FeatureCollection',features=output)),('unwrapped-reference.json',examples)]:
        (OUT/f).write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    with (OUT/'measurements.csv').open('w',newline='')as fp:
        w=csv.DictWriter(fp,fieldnames=results[0],lineterminator='\n');w.writeheader();w.writerows(results)
    summary={'cases':5,'controls':3,'alternate_order_checks':permutations,'parts':sum(r['parts']for r in results[:5]),
             'interior_wall_pairs':sum(x['interior_pairs']for x in results),'maximum_error_pct':max(x['split_error_pct']for x in results),
             'max_old_m':max(x['naive_longest_edge_m']for x in results),'max_new_m':max(x['split_longest_edge_m'] for x in results if not x['control']),
             'shapely':shapely.__version__,'geos':shapely.geos_version_string}
    (OUT/'metrics.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary)
if __name__=='__main__':
    if not __debug__:raise SystemExit('Run with assertions enabled')
    run()
