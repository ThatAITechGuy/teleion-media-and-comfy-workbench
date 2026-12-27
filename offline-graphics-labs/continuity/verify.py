from pathlib import Path as P
import csv,json,hashlib,math,statistics
from fractions import Fraction as Q
from fps_plan import fixed
root=P(__file__).resolve().parent
def load(k):return json.loads((root/k).read_text())
def read(k):
    with(root/k).open()as f:return list(csv.DictReader(f))
def check():
    data=load('measured.json');rows=read('Conditions.csv')
    assert len(data['seeds'])==3 and len(rows)==len(data['all'])==36
    assert len(data['mean'])==12
    for m in data['mean']:
        vs=[r for r in rows if r['method']==m['method']]
        assert len(vs)==3
        for key in ('lag1','lag12','lag48','screen','raw','raw12','p999','detail','clipped'):
            assert abs(statistics.mean(float(v[key])for v in vs)-m[key])<1e-9
        assert sum(v['passes']=='True'for v in vs)==m['pass_count']
    times=read('Timing.csv');assert len(times)==76
    for t in times:
        plan=list(fixed(int(t['frames']),t['in_fps'],t['out_fps']))
        assert len(plan)==int(t['planned'])
        assert abs(Q(len(plan),1)/Q(t['out_fps'])-int(t['frames'])/Q(t['in_fps']))<=1/Q(t['out_fps'])
    assert sum(abs(float(r['old_error_ms']))*float(Q(r['out_fps']))>1000.001 for r in times)==48
    assert len([x for x in load('controls.json')['cuts']if x['frame']==48 and x['with_reset']==0])==2
    assert max(x['error']for x in load('replay.json')['validations'])<.000002
    for digest in (root/'SHA256SUMS.txt').read_text().splitlines():
        h,k=digest.split('  ',1)
        assert not P(k).is_absolute()and '..'not in P(k).parts
        assert hashlib.sha256((root/k).read_bytes()).hexdigest()==h
    print('Verified 12 methods, 36 conditions, 76 timing comparisons, visibility controls and package hashes.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable checks.')
    check()
