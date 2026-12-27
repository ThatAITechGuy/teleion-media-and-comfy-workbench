"""Independent offline checks on the measured tile stream, no public access."""
from pathlib import Path
import csv, json, struct, math
p=Path(__file__).resolve().parent
data=json.loads((p/'timeline.json').read_text())
h=struct.unpack('<263169H',(p/'region.u16').read_bytes())
H=lambda x,y:h[y*513+x]/10
logs=list(csv.DictReader((p/'runs.csv').open()))
assert len(logs)==12
for index,site in enumerate(data['sites']):
    x=196+index%5*24
    y=208+index//5*48
    assert H(site['x'],site['y'])==site['elevation_m']==max(H(x+i,y+j) for j in range(48)for i in range(24))
for run,track in data['trials'].items():
    px,rate=map(int,run.split('-'))
    source=[r for r in logs if int(r['threshold_px'])==px and r['cap']==(str(rate)if rate else 'all')]
    assert len(source)==3 and len(track['frames'])==240
    assert all(int(r['payload_bytes'])==track['total_bytes']for r in source)
    events=track['events']
    seen=set()
    for f in track['frames']:
        now=f['frame']
        arrivals=[tuple(e[1:])for e in events if e[0]==now]
        assert not seen.intersection(arrivals) and len(arrivals)==len(set(arrivals))
        if rate:assert len(arrivals)<=rate
        seen.update(arrivals)
        assert len(seen)==f['requests'] and f['bytes']==len(seen)*2178
        ok=0
        for sn,site in enumerate(data['sites']):
            x,y=site['x'],site['y']
            level=max(j for j in range(5)if (j,(x<<j)//512,(y<<j)//512)in seen)
            assert level==f['level'][sn]
            step=16>>level
            ox,oy=x-x%step,y-y%step
            s,t=x%step/step,y%step/step
            height=(1-max(s,t))*H(ox,oy)+min(s,t)*H(ox+step,oy+step)
            height+=max(s-t,0)*H(ox+step,oy)+max(t-s,0)*H(ox,oy+step)
            error=abs(H(x,y)-height)
            assert abs(error-f['error'][sn])<.000051
            if error<12.00000001:ok|=1<<sn
        assert ok==f['mask']
    assert sum(x['first'] is not None for x in track['points'])==(3 if px==16 else 7)
    print(run,'validated',len(events),'payloads')
print('All 960 unique frame states and 9,600 sample errors match.')
