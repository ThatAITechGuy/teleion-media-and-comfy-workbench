"""A dated fresh Hugging Face inventory. Metadata only, with a revision cross-check."""
import json,datetime,pathlib,sys,re,time,urllib.parse as url,os
P=pathlib.Path
root=P(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'world-index'))
from scan import get
os.chdir(root)
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def search(queries,suffix):
    results={}
    for query in queries:
        rows=get('?'+url.urlencode(dict(search=query,limit=18)))
        if rows is None:continue
        results[query]=[{k:x.get(k)for k in ('id','createdAt','lastModified','pipeline_tag','gated','private','library_name')}for x in rows]
        print(query,', '.join(x['id']for x in rows[:5]),flush=True)
        P('evidence/search-'+suffix+'.json').write_text(json.dumps(dict(checked=stamp(),terms=results),indent=2)+'\n')
        time.sleep(.85)
def inspect(ids):
    for i in ids:
        assert re.fullmatch(r'[0-9A-Za-z._-]+/[0-9A-Za-z._-]+',i)
        record=get('/'+i+'?blobs=true')
        if not record:continue
        ref=record['sha'];assert re.fullmatch(r'[a-f0-9]{40}',ref)
        time.sleep(.8)
        pin=get('/'+i+'/revision/'+ref+'?blobs=true')
        if not pin:continue
        assert pin['sha']==ref and pin.get('id')==record.get('id') and pin['siblings']==record['siblings']
        item={k:record.get(k)for k in ('id','sha','gated','private','library_name','pipeline_tag','author','createdAt','lastModified')}
        item['checked']=stamp()
        item['metadata']={k:(record.get('cardData')or{}).get(k)for k in ('base_model','license','license_name','license_link','tags')}
        item['files']=[dict(path=t['rfilename'],size=t.get('size'),object=t.get('blobId'),sha256=(t.get('lfs')or{}).get('sha256'))for t in record.get('siblings')or[]]
        weights=[t for t in item['files']if t['path'].lower().endswith(('.safetensors','.pt','.pth','.ckpt','.bin','.pkl','.onnx','.tar','.gguf','.npz','.tflite'))]
        print(item['id'],ref[:10],len(weights),len(item['files']),item['metadata']['license'],item['gated'],[str((e['path'],e['size']))[:91]for e in weights[:2]],flush=True)
        P('verify/'+i.replace('/','--')+'.json').write_text(json.dumps(item,indent=2)+'\n')
        time.sleep(.8)
if __name__=='__main__':
    if len(sys.argv)<2:
        search(['SVBRDF','PBR material','rgb2pbr','Material-Anything','StableMaterials','MatForger','Marigold-normals','surface normal','DSINE','MatAnyone','BiRefNet','Video-Depth-Anything','VideoDepthAnything','Depth-Anything-3','DiffuseHDR','HDRI','HDR sky','lighting estimation','DehazeFormer','fog removal','atmospheric scattering','video matting','PBR textures','BRDF','microfacet','texture compression','normal roughness','Specular','PBR-Mate','SUPRA-Tex','PBR','light estimation','albedo estimation'],'first')
    elif sys.argv[1]=='find':search(sys.argv[3:],sys.argv[2])
    else:inspect(sys.argv[1:])
