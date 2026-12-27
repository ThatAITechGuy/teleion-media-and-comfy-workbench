from pathlib import Path
import json, csv, os,base64,zipfile,shutil
from PIL import Image
os.chdir(Path(__file__).resolve().parent)
p=Path
src=p('../../runs')
sets={'T16':'README.md protocol.md tangent.py mirrored-authored.gltf mirrored-derive.gltf control-authored.gltf control-derive.gltf normal.frag Normal.png errors.csv results.json schema-audit.json structure.py',
      'T17':'README.md protocol.md coverage.py verify.py coverage.csv summary.json hashes.json'}
files=[]
for group,names in sets.items():
 p(group).mkdir(exist_ok=True)
 for name in names.split():
    f=p(group)/name;shutil.copyfile(src/f,f);files.append(f)
masks=sorted((src/'T17/maps').glob('*.png'))
assert len(masks)==182
with zipfile.ZipFile('T17/leaf-masks.zip','w',compression=zipfile.ZIP_DEFLATED)as z:
 for f in masks:z.write(f,'maps/'+f.name)
files.append(p('T17/leaf-masks.zip'))
def encode(raw):return base64.b64encode(raw).decode()
def structure(path):return json.loads(p(path).read_text())
raw={f.stem:encode(f.read_bytes())for f in masks}
data={'masks':raw,'stats':structure('T17/summary.json'),'experiments':list(csv.DictReader(open('T17/coverage.csv'))),'tests':structure('T16/results.json')['tests'],'normals':encode(Image.open('T16/Normal.png').tobytes()),'shader':p('T16/normal.frag').read_text()}
html=p('template.html').read_text().replace('__MATERIALS__',json.dumps(data,separators=(',',':')).replace('<','\\u003c'))
p('index.html').write_text(html)
target=p.home()/'Downloads'/'Teleion-Intel-Bits-2026-12-27'/'Materials-workbench.zip'
with zipfile.ZipFile(target.with_suffix('.building'),'w',compression=zipfile.ZIP_DEFLATED)as z:
 z.writestr('index.html',html.replace('../index.html','T16/README.md').replace('Creator guide ↗','Study notes ↗'))
 for f in files:z.write(f,f.as_posix())
 for f in masks:z.write(f,'T17/maps/'+f.name)
with zipfile.ZipFile(target.with_suffix('.building'))as z:
 assert z.testzip()==None
 print(len(z.namelist()),'items',len(html),'HTML bytes')
target.with_suffix('.building').replace(target)
