from pathlib import Path
import csv, json, os, zipfile, struct, shutil
os.chdir(Path(__file__).resolve().parent)
p=Path
runs=p('../../runs')
files={
 'T39':'README.md protocol.md gallery.cpp seam.cpp results.csv source-pins.json',
 'T40':'README.md protocol.md edge.rs refine.rs prepare.py verify.py region.u16 edge-summary.json results.csv refinement.csv tests.log refine-tests.log',
 'T41':'README.md protocol.md speed.py speed.csv log.json',
 'T03':'README.md protocol.md timeline.json descent.py retrieved.json region.u16 runs.csv verify.py points.csv bounds.csv',
 'T12':'README.md protocol.md baseline.json fixed.json'}
items=[]
for k,v in files.items():
 p(k).mkdir(exist_ok=True)
 for f in v.split():
  target=p(k)/f;shutil.copyfile(runs/target,target);items.append(target)
def rows(f):return list(csv.DictReader(open(f)))
def read(f):return json.load(open(f))
z=struct.unpack('<263169H',p('T40/region.u16').read_bytes())
profiles=dict(north=z[:513],south=z[-513:],west=z[::513],east=z[512::513])
seq=read('T41/log.json')
times=[]
for row in rows('T41/speed.csv'):
 if row['trial']!='1':continue
 key=row['frames']+'-'+row['threshold']+'-'+row['quota'].replace('all','0')
 history=[r['mask'].bit_count()for r in seq[key]['frames']]
 assert history[-1]==int(row['last_ready']) and sum(history)==int(row['point_frames'])
 times.append(dict(**row,line=history))
pins=read('T39/source-pins.json')
pack={'z':profiles,'speed':times,'refine':rows('T40/refinement.csv'),'points':rows('T40/results.csv'),'pins':pins,'seams':rows('T39/results.csv'),'restore':read('T12/fixed.json')['cases']}
assert len(times)==16
html=p('template.html').read_text().replace('__DATA__',json.dumps(pack,ensure_ascii=False,separators=(',',':'))).replace('__NOTICE__',next(line for line in p('T40/README.md').read_text().splitlines()if line.startswith('produced using Copernicus')))
p('index.html').write_text(html)
destination=p.home()/'Downloads/Teleion-Intel-Bits-2026-12-27/Rendering-checks.zip'
with zipfile.ZipFile(destination.with_suffix('.building'),'w',zipfile.ZIP_DEFLATED)as z:
 for f in items:
  if f.suffix!='.u16':assert all(x not in f.read_text() for x in ['/Users/','sender_key','Bearer ','gmail.com','drive.google.com','docs.google.com'])
  z.write(f,f.as_posix())
 z.writestr('index.html',html.replace('../index.html','T40/README.md').replace('Creator guide ↗','Terrain notes ↗'))
with zipfile.ZipFile(destination.with_suffix('.building'))as z:assert z.testzip() is None
destination.with_suffix('.building').replace(destination)
print('Exported',len(items)+1,'files',destination.stat().st_size)
