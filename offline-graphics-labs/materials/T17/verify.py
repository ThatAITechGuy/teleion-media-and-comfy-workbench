"""Verify PNG content, cutoff, attainable count, scale and aggregate errors."""
from pathlib import Path
from hashlib import sha256
import json,csv,math,statistics
from PIL import Image
root=Path(__file__).resolve().parent
signatures=json.loads((root/'hashes.json').read_text())
def values(key):
    name=key.lower()+'.png'
    p=root/'maps'/name
    assert signatures[name]==sha256(p.read_bytes()).hexdigest()
    with Image.open(p)as im:
        assert im.mode=='L'and im.size[0]==im.size[1]
        return list(im.tobytes())
with (root/'coverage.csv').open()as f:
    rows=list(csv.DictReader(f))
assert len(signatures)==182 and len(rows)==84
for row in rows:
    n=int(row['side']);name=row['name'];k=int(row['level']);factor=1<<k;scale=float(row['scale'])
    assert n*factor==256
    src=values(name+'-src')
    original=sum(v>=128 for v in src)
    assert original==int(row['source_pixels'])
    sums=[]
    for y in range(0,256,factor):
        for x in range(0,256,factor):
            sums.append(sum(sum(src[r*256+x:r*256+x+factor])for r in range(y,y+factor)))
    assert len(sums)==n*n
    for method,r in [('plain',1),('fit',scale)]:
        data=values(f'{name}-{method}-{k}')
        expected=[min(255,math.floor(s*r/(factor*factor)+.5))for s in sums]
        if data!=expected:
            disagreement=[(a,b)for a,b in zip(data,expected) if a!=b]
            assert max(abs(a-b)for a,b in disagreement)==1
            # Binary floating-point ties can differ by one intensity, never classification.
            assert all((a>=128)==(b>=128)for a,b in disagreement)
        alive=sum(z>=128 for z in data)
        assert alive==int(row[method+'_count'])
        assert abs(float(row[method+'_error_pp'])-abs(100*(alive/(n*n)-original/65536)))<1e-10
        occupied=sum(any(data[y*n+x]>=128 for x in range(n)if abs((x+.5)/n-.5)<.204) for y in range(n) if .8<=(y+.5)/n<=.965)
        assert occupied==int(row[method+'_stem_rows'])
    freq={}
    for val in sums:
        if val>0:freq[val]=freq.get(val,0)+1
    num=0;possible=[0]
    for level in sorted(freq,reverse=True):
        num+=freq[level];possible.append(num)
    assert abs(int(row['fit_count'])*65536-original*n*n)==min(abs(m*65536-original*n*n) for m in possible)
actual=[q for q in rows if q['is_control']=='False']
summary=json.loads((root/'summary.json').read_text())
for key in ('plain','fit'):
    assert abs(statistics.mean(float(r[key+'_error_pp'])for r in actual)-summary['mean_'+key+'_error_pp'])<1e-10
print('Checked all 182 PNGs, 60 leaf levels and 24 controls with source-block sums and exact classification counts.')
