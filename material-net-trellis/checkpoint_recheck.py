from inspect_material import *
manifest=json.load(open('evidence/rechecked.json')) if P('evidence/rechecked.json').exists()else[]
seen={(t['id'],t['revision']) for t in manifest if t.get('matched')}
for f in sorted(P('verify').glob('*.json')):
 card=json.load(open(f));name=card['id']
 if (name,card['sha'])in seen:continue
 query=get('?'+url.urlencode(dict(search=name,limit=10)))
 if query is None:continue
 hits=[k['id']for k in query]
 time.sleep(.9)
 item=get('/'+name+'/revision/'+card['sha']+'?blobs=true')
 if item is None:continue
 new=[dict(path=t['rfilename'],size=t.get('size'),object=t.get('blobId'),sha256=(t.get('lfs')or{}).get('sha256'))for t in item.get('siblings')or[]]
 matched=card['files']==new and item['sha']==card['sha']
 manifest.append(dict(id=name,revision=card['sha'],query_hits=hits,exact=name in hits,checked=stamp(),matched=matched,count=len(new)))
 P('evidence/rechecked.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print(name,name in hits,matched,len(new),flush=True)
 if not matched:raise SystemExit('Hold changed inventory')
 time.sleep(.9)
print(len(manifest),sum(t['count']for t in manifest))
