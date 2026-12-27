from pathlib import Path as P
import json,hashlib,datetime as dt,time,urllib.parse as url,subprocess as sp
base=P('evidence/cards');log=[]
for f in sorted(P('verify').glob('*.json')):
    d=json.load(open(f));name=d['id'];stamp=dt.datetime.now(dt.timezone.utc).isoformat()
    if not any(t['path']=='README.md'for t in d['files']):continue
    link='https://huggingface.co/'+name+'/raw/'+d['sha']+'/README.md'
    path=base/(f.stem+'.md')
    a=sp.run(['curl','-q','-fsS','--max-time','18','--proto','=https','--max-filesize','580000','-w','\n%{http_code}',link],capture_output=True)
    data,_,code=a.stdout.rpartition(b'\n')
    if code==b'429':print('Rate limited. Stop.');break
    status=code.decode(errors='replace')
    t=next(t for t in d['files']if t['path']=='README.md')
    ok=a.returncode==0 and code==b'200'and len(data)==t['size'] and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==t['object']
    if ok:path.write_bytes(data)
    print(name,status,len(data),ok,flush=True)
    log.append(dict(id=name,url=link,receipt=status,matched=ok,checked=stamp))
    P('evidence/card-review.json').write_text(json.dumps(log,indent=2))
    time.sleep(.85)
