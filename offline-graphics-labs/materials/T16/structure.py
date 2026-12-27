"""Validate local examples against the pinned JSON schema set. No remote resolver."""
from pathlib import Path
import json, hashlib, sys, copy
from jsonschema import Draft202012Validator
from referencing import Registry,Resource
root=Path(__file__).resolve().parent
revision='748284ce8a88a147e7369ac404963d561a80b44f'
pin=root/'official-schemas.json'
if pin.exists():
    info=json.loads(pin.read_text())
    assert info['revision']==revision
    docs=info['files']
else:
    if len(sys.argv)<2:raise SystemExit('Give the local schema directory from the revision in schema-audit.json')
    fs=Path(sys.argv[1])
    docs={n:json.loads((fs/n).read_text())for n in json.loads((root/'schema-audit.json').read_text())['blobs']}
assert len(docs)==33
values={v['$id']:Resource.from_contents(v)for v in docs.values()}
schema=docs['glTF.schema.json']
reg=Registry().with_resources(values.items())
check=Draft202012Validator(schema,registry=reg)
result={}
for file in sorted(root.glob('*.gltf')):
    doc=json.loads(file.read_text())
    errors=list(check.iter_errors(doc))
    assert not errors,[e.message[:100]for e in errors]
    control=copy.deepcopy(doc)
    control['accessors'][0]['count']=0
    bad=list(check.iter_errors(control))
    assert bad and any('count' in e.path for e in bad)
    result[file.name]=dict(bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),errors=0,rejected_zero_count=True)
    print(file.name,'pass, invalid count caught')
assert len(result)==4
if pin.exists():
    audit={k:v for k,v in info.items()if k!='files'}
    audit['results']=result
    (root/'schema-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
else:
    assert json.loads((root/'schema-audit.json').read_text())['results']==result
