from pathlib import Path
import json,subprocess,hashlib
root=Path(__file__).resolve().parent
fs=[root/('Terrain-'+k+'.mp4') for k in ['A','B']]
def read(cmd):return subprocess.check_output(cmd).decode()
files={}
for f in fs:
 info=json.loads(read(['ffprobe','-loglevel','error','-show_streams','-show_format','-of','json',str(f)]))
 video=info['streams'][0]
 assert len(info['streams'])==1 and video['codec_type']=='video'
 assert video['r_frame_rate']=='24/1' and (video['width'],video['height'])==(1080,1920)
 assert int(video['nb_frames'])==432 and abs(float(info['format']['duration'])-18)<0.02
 files[f.name]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size}
def hashed(f):
 s=read(['ffmpeg','-hide_banner','-loglevel','error','-i',str(f),'-map','0:v:0','-f','framehash','-hash','sha256','-'])
 return [q.split(',')[-1].strip() for q in s.splitlines() if not q.startswith('#')]
a,b=map(hashed,fs)
assert len(a)==len(b)==432
diff=[n for n,(x,y) in enumerate(zip(a,b)) if x!=y]
assert diff==list(range(72)),(len(diff),diff[-1])
report=dict(files=files,audio=False,width=1080,height=1920,frames=432,fps=24,seconds=18,changed_frames=len(diff),first_identical_frame=72,remaining_identical_frames=360)
(root/'verification.json').write_text(json.dumps(report,indent=2))
print(report)
