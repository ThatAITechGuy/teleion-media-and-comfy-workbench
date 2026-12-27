import cut_check as c, tempfile, pathlib, json
result=[]
with tempfile.TemporaryDirectory() as root:
    p=pathlib.Path(root)
    for b in [0,2]:
        src=p/'full.mp4'
        c.synthetic(src,'24/1',48,b)
        baseline=c.hashes(src);seq={x:i for i,x in enumerate(baseline)}
        for start in [37,48]:
            for name in ('copy','shift','decoded'):
                target=p/('test.mkv' if name=='decoded' else 'test.mp4')
                c.extract(src,target,name,start,48,24)
                h=c.hashes(target);ids=[seq.get(z)for z in h]
                packets=c.packets(target)
                entry=dict(bframes=b,start=start,mode=name,shown=ids,first_pts=packets[0]['pts_time'],last_pts=packets[-1]['pts_time'],sequence_offset=next((i for i,x in enumerate(ids)if x==start),-1),missing_samples=list(set(range(start,start+48))-set(ids)))
                result.append(entry)
                print(b,start,name,len(ids),ids[:3],ids[-4:],len(entry['missing_samples']),flush=True)
pathlib.Path('diagnostic.json').write_text(json.dumps(result,indent=2))
