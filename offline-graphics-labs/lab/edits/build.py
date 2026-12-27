from pathlib import Path
import json,csv,os
os.chdir(Path(__file__).resolve().parent)
rows=list(csv.DictReader(open('trial1.csv')))
sample=json.load(open('diagnostic.json'))
assert len(rows)==36 and len(sample)==12
for r in sample:
 a=next(t for t in rows if t['fps']=='24/1' and t['method']==r['mode'] and int(t['B_max'])==r['bframes'] and int(t['start_frame'])==r['start'])
 assert len(r['shown'])==int(a['visible_count']) and not r['missing_samples']
 r['packets']=int(a['packet_count'])
 r['discard']=int(a['discard_flags'])
 r['exact']=a['exact_visible']=='True'
 assert r['exact']==(r['shown']==list(range(r['start'],r['start']+48)))
print(len(rows),'outputs,',len(sample),'frame traces')
assert [sum(r['method']==k and r['exact_visible']=='True'for r in rows)for k in ('copy','shift','decoded')]==[6,3,12]
Path('index.html').write_text(Path('story.tpl').read_text().replace('@@sample@@',json.dumps(sample)))
