from pathlib import Path
import csv, re, time, subprocess as sp, statistics, json, os
P=Path
os.environ['LC_ALL']='C'
version=sp.check_output(['/usr/bin/usdtree','--version'],text=True).strip()
print(version,flush=True)
read=lambda cmd:sp.check_output(cmd,text=True)
def command(f,light):
 return ['/usr/bin/usdtree','--flatten','--attributes']+(['--unloaded'] if light else [])+['fixture/'+f+'.usda']
def probe(s):
 return [s.count('District_'),s.count('.extentsHint'),s.count('.xformOp:translate'),s.count('Building_')]
def check_geometry(file):
 text=read(['/usr/bin/usdcat','--flatten','fixture/'+file+'.usda'])
 groups=text.split('def Xform "District_')[1:]
 assert len(groups)==20
 for j,part in enumerate(groups):
  attrs=part.split('def Cube "Building_')
  assert len(attrs)==145
  h=attrs[0];assert int(h[:2])==j
  expect=re.search(r'extentsHint = \[\(([^)]+)\), \(([^)]+)\)\]',h)
  if not expect:raise ValueError(h[:480])
  nums=lambda s:tuple(map(float,s.split(',')))
  xform=nums(re.search(r'xformOp:translate = \(([^)]+)\)',h)[1])
  assert xform==((j%5)*50,(j//5)*50,0)
  corners=[]
  for cube in attrs[1:]:
   def triple(t):return nums(re.search(t+r' = \(([^)]+)\)',cube)[1])
   center=triple('xformOp:translate')
   scale=triple('xformOp:scale')
   r=float(re.search(r'size = ([.0-9]+)',cube)[1])/2
   for sign in (-1,1):corners.append(tuple(c+sign*k*r for c,k in zip(center,scale)))
  for field,op in [(1,min),(2,max)]:
   assert nums(expect[field])==tuple(map(op,zip(*corners)))
 return len(groups)
for f in ['visible','buried']:
 validation=sp.run(['/usr/bin/usdchecker','fixture/'+f+'.usda'],capture_output=True,text=True)
 print(f,validation.returncode,validation.stdout[:130],validation.stderr[:140],flush=True)
 assert validation.returncode==0
 print('bounds',check_geometry(f),flush=True)
 for unloaded in [False,True]:
  r=probe(read(command(f,unloaded)))
  print(f,unloaded,r,flush=True)
  assert r==[20,0 if f=='buried' and unloaded else 20,20 if unloaded else 2900,0 if unloaded else 2880]
rows=[]
for trial in range(13):
 for light in ([False,True] if trial%2==0 else [True,False]):
  t=time.perf_counter_ns()
  r=sp.run(['/usr/bin/time','-l',*command('visible',light)],check=True,capture_output=True)
  ms=(time.perf_counter_ns()-t)/1e6
  s=r.stderr.decode()
  metrics=[int(re.search(r'([0-9]+)\s+'+name,s)[1])for name in ['maximum resident set size','peak memory footprint']]
  counts=probe(r.stdout.decode())
  assert counts==[20,20,20 if light else 2900,0 if light else 2880]
  if trial:rows.append(dict(trial=trial,mode='unloaded' if light else 'full',elapsed_ms=round(ms,3),rss_bytes=metrics[0],peak_bytes=metrics[1],listing_bytes=len(r.stdout)))
with open('times.csv','w')as fp:
 w=csv.DictWriter(fp,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
out={m:{k:statistics.median(r[k] for r in rows if r['mode']==m)for k in list(rows[0])[2:]}for m in ('full','unloaded')}
print(out,flush=True)
P('medians.json').write_text(json.dumps(out,indent=2))
