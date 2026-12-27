from pathlib import Path
import subprocess as sp, json, tempfile,csv
p=Path(__file__).resolve().parent
movie=p/'Terrain-A.mp4'
def read(*args):return sp.check_output(args,text=True)
def hashes(source):
 raw=read('ffmpeg','-v','error','-threads','2','-i',str(source),'-map','0:v:0','-fps_mode','passthrough','-f','framehash','-hash','sha256','-')
 return [r.split(',')[-1].strip()for r in raw.splitlines()if not r.startswith('#')]
def packets(source):
 return json.loads(read('ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts_time,dts_time,flags','-of','json',str(source)))['packets']
ref=hashes(movie);orig=packets(movie)
assert len(ref)==432 and 'K' in orig[48]['flags'] and 'K' not in orig[37]['flags']
methods=['mp4_copy','copy_shift_to_zero','trim_lossless']
result=[]
with tempfile.TemporaryDirectory()as d:
 for pos in [37,48]:
  for mode in methods:
   file=Path(d)/(mode+('.mkv' if mode=='trim_lossless' else '.mp4'))
   cmd=['ffmpeg','-y','-v','error','-threads','2']
   if mode=='trim_lossless':
    cmd+=['-i',str(movie),'-vf',f'trim=start_frame={pos}:end_frame={pos+48},setpts=PTS-STARTPTS','-an','-c:v','ffv1','-threads','2']
   else:
    cmd+=['-ss',f'{pos/24:.6f}','-i',str(movie),'-t','2','-map','0:v:0','-an','-c:v','copy']
    if mode=='copy_shift_to_zero':cmd+=['-avoid_negative_ts','make_zero']
   sp.run(cmd+[str(file)],check=True)
   output=hashes(file);pack=packets(file)
   hits=[j for j in range(len(ref)) if ref[j:j+len(output)]==output]
   row=dict(start_frame=pos,mode=mode,output_frames=len(output),packets=len(pack),negative_pts=sum(float(t['pts_time'])<0 for t in pack),discard_marked=sum('D' in t['flags'] for t in pack),exact_visible=output==ref[pos:pos+48],exact_start=hits[0] if len(hits)==1 else None,exact_last=hits[0]+len(output)-1 if len(hits)==1 else None,output_bytes=file.stat().st_size)
   print(row,flush=True);result.append(row)
   if mode=='trim_lossless':assert row['exact_visible']
with (p/'trim-results.csv').open('w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(result[0]));w.writeheader();w.writerows(result)
