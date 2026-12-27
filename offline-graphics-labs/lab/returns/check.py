from pathlib import Path
from playwright.sync_api import sync_playwright
import json,csv,hashlib,base64,shutil,subprocess as sp,os,sys
root=Path(__file__).resolve().parent
os.chdir(root)
P=Path
preview='preview'in sys.argv
P('studio.test.html').write_text('<!doctype html><meta charset=utf-8><canvas id=machine width=720 height=1280></canvas><script>'+P('draw.js').read_text()+'''\nconst p=new ReturnMachine(document.querySelector('canvas'))
function snap(f,variant){p.draw(f,{variant});return p.c.toDataURL('image/png').split(',')[1]}</script>''')
with sync_playwright()as pw:
 b=pw.chromium.launch(headless=True,executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
   timeout=120000,args=['--disable-background-networking','--disable-sync'])
 a=b.new_page(offline=True,service_workers='block',viewport={'width':840,'height':1300})
 a.set_default_timeout(60000)
 errors=[];calls=[]
 a.on('pageerror',lambda e:errors.append(str(e)[:175]))
 a.on('request',lambda r:calls.append('external') if r.url.startswith('http')else None)
 a.goto((root/'studio.test.html').as_uri())
 assert not errors,errors
 rows=a.evaluate("""()=>Array.from({length:192},(_,i)=>p.sample(i,'loop'))""")
 with open('trajectory.csv','w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=['frame']+list(rows[0]),lineterminator='\n')
  w.writeheader()
  for i,r in enumerate(rows):w.writerow({'frame':i,**r})
 assert rows[0]==rows[-1]
 assert all(132.999<r['x']<553.001 and -.001<r['z']<320.001 for r in rows)
 assert all(abs(r['lift']-r['z'])<.001 for r in rows if r['x']<150)
 falling=[r for r in rows if 3.68<r['t']<3.68+(640/(9.81/.004))**.5]
 assert len(falling)>=10 and all(abs(s['x']-553)<1e-5 for s in falling)
 h=8/191
 accel=[.004*(z['z']-2*y['z']+x['z'])/h**2 for x,y,z in zip(falling,falling[1:],falling[2:])]
 assert all(abs(g+9.81)<1e-7 for g in accel)
 assert all(r['gate']>.999 for r in falling)
 if preview:
  for t in (0,42,71,96,110,135,179):
   P('check-'+str(t)+'.png').write_bytes(base64.b64decode(a.evaluate("i=>snap(i,'loop')",t)))
  print('Preview states verified.',len(rows),len(falling),len(accel),b.version,flush=True)
 else:
  print('Rendering with',b.version,flush=True)
  assert shutil.disk_usage('.').free>350000000
  proc=[]
  for suffix in ('A','B'):
   proc.append(sp.Popen(['ffmpeg','-nostdin','-y','-v','error','-threads','1','-f','image2pipe','-framerate','24','-vcodec','png','-i','pipe:0','-an','-c:v','libx264','-threads','1','-filter_threads','1','-preset','veryfast','-qp','17','-g','1','-bf','0','-pix_fmt','yuv420p','-movflags','+faststart','Return-'+suffix+'.mp4'],stdin=sp.PIPE))
  digests=[];hold=b''
  for i in range(192):
   p=base64.b64decode(a.evaluate("i=>snap(i,'loop')",i))
   if i==179:hold=p
   alt=base64.b64decode(a.evaluate("i=>snap(i,'hold')",i))if i>=180 else p
   if i>=180:assert alt==hold and alt!=p
   if not i:P('cover.png').write_bytes(p)
   digests.append(hashlib.sha256(p).hexdigest())
   proc[0].stdin.write(p);proc[1].stdin.write(alt)
   if i%48==0:print('Frame',i,flush=True)
  assert digests[0]==digests[-1]
  for x in proc:x.stdin.close();assert x.wait()==0
 assert not calls and not errors,(errors,calls)
 b.close()
