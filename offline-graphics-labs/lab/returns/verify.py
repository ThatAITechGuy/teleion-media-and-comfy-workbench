from pathlib import Path
import os,json,csv,subprocess as sp,hashlib
os.chdir(Path(__file__).resolve().parent)
results={};png=[]
for letter in ('A','B'):
    file=Path('Return-'+letter+'.mp4')
    d=json.loads(sp.check_output(['ffprobe','-v','error','-show_packets','-show_streams','-of','json',str(file)]))
    assert len(d['streams'])==1
    track=d['streams'][0]
    assert (track['width'],track['height'],track['avg_frame_rate'])==(720,1280,'24/1')
    assert float(track['duration'])==8 and track['codec_name']=='h264'
    assert len(d['packets'])==192
    for i,k in enumerate(d['packets']):assert abs(float(k['pts_time'])-i/24)<1e-6
    log=sp.check_output(['ffmpeg','-v','error','-threads','1','-xerror','-i',str(file),'-threads','1','-f','framehash','-hash','sha256','pipe:1'],text=True)
    hashes=[x.split(',')[-1].strip()for x in log.splitlines()if not x.startswith('#')]
    assert len(hashes)==192
    results[letter]={'file':file.name,'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),
      'duration_seconds':8,'fps':24,'frames':len(hashes),'size':[720,1280],'audio':False,
      'distinct_frames':len(set(hashes)),'loop_closes':hashes[0]==hashes[-1]}
    png.append(hashes)
a,b=png;diff=[n for n,(x,y)in enumerate(zip(a,b))if x!=y]
print('Different indices',diff)
print('Closed loop',a[0]==a[-1],b[0]==b[-1],len(set(a)),len(set(b)))
assert diff==list(range(180,192))
assert a[0]==a[-1]and b[0]!=b[-1]and len(set(b[179:]))==1
results['only_differences']=diff
results['shared_frames']=180
Path('Verification.json').write_text(json.dumps(results,indent=2)+'\n')
with open('frames.csv','w',newline='')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['frame','A_sha256','B_sha256','match'])
 for n,(x,y)in enumerate(zip(a,b)):w.writerow([n,x,y,x==y])
