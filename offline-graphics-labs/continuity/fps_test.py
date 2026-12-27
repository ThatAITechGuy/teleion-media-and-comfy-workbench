from fps_plan import *
import csv,json,random
from pathlib import Path
def summary():
    rows=[]
    for rate in ['30','30000/1001','24','25','50','60','60000/1001','24000/1001']:
        source=Q(rate)
        for out in [Q(8),Q(12),Q(15),Q(24),source]:
            if out>source or (out==24 and source==24 and any(r['in_fps']=='24'and r['out_fps']=='24'for r in rows[-1:])):continue
            for seconds in (4,60):
                if any(r['in_fps']==rate and r['out_fps']==str(out) and r['nominal']==seconds for r in rows):continue
                n=int(source*seconds+Q(1,2))
                old_step=int(source//out)
                old=[i for i in range(n)if (i+1)%old_step==0]
                new=list(fixed(n,source,out,start='121/30'))
                assert all(a.source_index<b.source_index for a,b in zip(new,new[1:]))
                assert max(abs(x.displacement)for x in new)*source<=Q(1,2)
                actual=Q(n,1)/source;delta=Q(len(new),1)/out-actual
                assert abs(delta)*out<=Q(1,2)
                rows.append(dict(in_fps=rate,out_fps=str(out),nominal=seconds,frames=n,seconds=round(float(actual),7),
                  stride=old_step,old_count=len(old),old_seconds=float(Q(len(old),1)/out),
                  planned=len(new),output_seconds=float(Q(len(new),1)/out),first_offset=old[0],
                  old_error_ms=round(float(1000*(Q(len(old),1)/out-actual)),5),error_ms=round(float(1000*delta),5),
                  max_phase_ms=round(float(max(abs(x.displacement)for x in new)*1000),5)))
    assert len({(r['in_fps'],r['out_fps'],r['nominal'])for r in rows})==len(rows)
    assert len(rows)==76
    with open('Timing-recomputed.csv','w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    ref=next(r for r in rows if r['in_fps']=='30'and r['out_fps']=='24'and r['nominal']==4)
    assert ref['old_count']==120 and ref['old_seconds']==5 and ref['output_seconds']==4
    print('Duration outside one output frame',sum(abs(r['old_error_ms'])*float(Q(r['out_fps']))>1000.001 for r in rows),len(rows))
    print('4 s control',ref)
def check():
    from itertools import pairwise
    for pts,stop,hz in [([],1,1),([1,1],2,3),([3,2],5,8),([2,3],3,4),([1],3,0),([1],3,-1),([False],4,5),([1],4,1.1)]:
        try:list(times(pts,stop,hz))
        except (TypeError,ValueError):pass
        else:raise AssertionError('Accepted invalid timestamps')
    ref=list(times([Q(2),Q(4)],5,1));assert ref[1].source_index==0
    assert len(list(times([1],Q(1001,1000),1)))==1
    q=list(times(['2','2.04','2.08','2.31','2.35','2.4'],'2.44','24'))
    assert len(q)==11 and len({r.source_index for r in q})<len(q)
    print('Variable intervals',len(q),'pictures from',len({r.source_index for r in q}),'distinct inputs')
    rnd=random.Random(9190)
    for run in range(180):
        p=[rnd.randrange(-800,800)]
        for j in range(rnd.randint(1,34)):p.append(p[-1]+rnd.randrange(1,80))
        marks=[Q(k,1000)for k in p];end=marks[-1]+Q(rnd.randrange(1,90),1000)
        rate=Q(rnd.choice(['24000/1001',30,12,7,24,1,60]))
        plan=list(times(marks,end,rate))
        for q in plan:
            near=min(range(len(marks)),key=lambda k:(abs(q.output_time+marks[0]-marks[k]),k))
            assert near==q.source_index
        assert abs(len(plan)/rate-(end-marks[0]))<=1/rate
        assert all(y.source_index>=x.source_index for x,y in pairwise(plan))
    print('Independent nearest-time scans passed for 180 irregular clips.')
if __name__=='__main__':check();summary()
