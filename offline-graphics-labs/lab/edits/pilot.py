"""An original, silent edit demonstration based on decoded source-frame matches."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
from math import sin,pi
import os,sys,csv,subprocess,json
import numpy as np
os.chdir(Path(__file__).resolve().parent)
source=Path('../order/Terrain-A.mp4')
trace=json.load(open('diagnostic.json'))
stats=list(csv.DictReader(open('trial1.csv')))
first=list(csv.DictReader(open('../order/trim-results.csv')))
assert all(int(z['output_bytes'])==1699734 for z in first[:2])
assert [sum(r['method']==m and r['exact_visible']=='True'for r in stats)for m in ('copy','shift','decoded')]==[6,3,12]
a,b,c=[x for x in trace if x['start']==37 and x['bframes']==0]
assert a['shown']==c['shown']==list(range(37,85))
assert b['shown']==list(range(85))
FPS=24;W,H=1080,1920;END=FPS*35
cream='#fff9eb';aqua='#94f4d8';orange='#ffab74';slate='#91aabb';mute='#b3c5cf';dark='#0b1d29'
Froot=Path('/System/Library/Fonts/Supplemental')
@lru_cache(None)
def face(kind,size):
 return ImageFont.truetype(str(Froot/{'type':'Courier New Bold','sans':'Arial Bold','serif':'Georgia','heavy':'Arial Black','normal':'Arial'}[kind])+'.ttf',size)
def put(d,x,y,t,size,col=cream,f='sans',width=858,anchor='l'):
 fnt=face(f,size);length=fnt.getlength(t)
 if length>width:
  size=int(size*width/length);fnt=face(f,size)
 if anchor=='r':x-=fnt.getlength(t)
 if anchor=='c':x-=fnt.getlength(t)/2
 bb=d.textbbox((x,y),t,font=fnt,anchor='lt')
 assert bb[0]>=45 and bb[2]<=1025 and bb[3]<=1760,(bb,t)
 d.text((x,y),t,font=fnt,fill=col,anchor='lt')
 return bb
def rect(d,xy,color='#12303e',r=24,ol=None):
 d.rounded_rectangle(xy,fill=color,radius=r,outline=ol,width=2)
def smooth(z):
 t=max(0,min(1,z));return t*t*(3-2*t)
def gradient():
 y,x=np.mgrid[:H,:W];p=np.clip(1-((x-540)/880)**2-((y-790)/1080)**2,0,1)
 img=Image.fromarray(np.stack([8+9*p,20+26*p,30+26*p],axis=2).astype('uint8'))
 d=ImageDraw.Draw(img)
 for i in range(54,1040,42):
  for j in range(120,1740,42):d.point((i,j),fill='#375162')
 return img
background=gradient()
def decode():
 w=396;h=704
 data=subprocess.check_output(['ffmpeg','-loglevel','error','-threads','1','-i',str(source),'-an','-vf',f'scale={w}:{h}:flags=lanczos','-frames:v','85','-pix_fmt','rgb24','-f','rawvideo','-'])
 frames=np.frombuffer(data,dtype='uint8').reshape(-1,h,w,3)
 assert len(frames)==85
 return [Image.fromarray(x) for x in frames]
footage=decode()
def frame_panel(img,d,x,y,idx,tag,col,show_frame=True):
 rect(d,(x,y,x+425,y+615),'#0c222d',26,'#3b535b')
 put(d,x+21,y+25,tag,32,col,'type',390)
 if idx<72:
  crop=footage[idx].crop((0,190,396,465))
 else:
  crop=footage[idx].crop((0,156,396,318))
 img.paste(crop,(x+14,y+int((595-crop.height)/2)))
 rect(d,(x+15,y+418,x+404,y+439),'#224755',6)
 rect(d,(x+15,y+418,x+19+385*idx/84,y+439),col,6)
 put(d,x+18,y+456,'0',24,mute,'type')
 put(d,x+402,y+456,'84',24,mute,'type',anchor='r')
 if show_frame:put(d,x+21,y+551,'Frame '+str(idx),37,col)
 else:put(d,x+21,y+555,'1,699,734 bytes',33,col,'type',387)
def headline(d,a,b,color):
 put(d,88,218,a,94,cream,'serif',868)
 put(d,88,336,b,94,color,'serif',868)
def note(d,lines):
 for j,s in enumerate(lines):put(d,88,1362+j*69,s,50,cream if j==0 else mute,'sans' if j==0 else 'normal',836)
def ribbon(d,y,active,kind):
 for j in range(85):
  x=91+j*10
  if j<37:color={'copy':slate,'shift':orange,'decoded':'#203948','goal':'#344754'}[kind]
  else:color=aqua
  d.rectangle([x,y,x+6,y+62],fill=color)
 if active is not None:
  x=94+10*active
  d.polygon([(x-12,y-23),(x+12,y-23),(x,y-5)],fill=cream)
  d.line((x,y-1,x,y+68),fill=cream,width=3)
 put(d,87,y+82,'0',31,slate,'type')
 put(d,461,y+82,'37',31,aqua,'type',anchor='c')
 put(d,944,y+82,'84',31,aqua,'type',anchor='r')
def number(d,x,y,n,label,color):
 put(d,x,y,n,80,color,'heavy',372)
 put(d,x,y+114,label,32,mute,'sans',390)
def render(n):
 img=background.copy();d=ImageDraw.Draw(img)
 t=n/FPS
 section=sum(t>=v for v in (4,9,14,19,24,30))
 accent=[aqua,aqua,aqua,orange,aqua,aqua,aqua][section]
 put(d,88,123,'FREE FILM TOOLS    /    EDIT LAB',29,aqua,'type')
 put(d,946,123,'0'+str(section+1)+' / 07',29,mute,'type',anchor='r')
 d.line((90,176,945,176),fill='#446470',width=2)
 if section==0:
  headline(d,'Two cuts.','Same file size.',aqua)
  step=min(32,round(24*max(0,t-.8)))
  frame_panel(img,d,88,521,37+step,'CUT A',aqua,False)
  frame_panel(img,d,536,521,step,'CUT B',orange,False)
  put(d,87,1230,'One starts 37 frames early.',56,orange,'sans')
  note(d,['Which one?', 'The source runs at 24 fps.'])
 elif section==1:
  u=t-4;headline(d,'We want','two seconds.',aqua)
  put(d,86,558,'37–84',159,cream,'heavy')
  put(d,92,757,'SOURCE FRAMES   /   ZERO-BASED',32,mute,'type')
  cursor=37+int(47*smooth((u-.45)/2.1))
  ribbon(d,905,cursor,'goal')
  put(d,86,1158,'24 × 2 = 48 frames',67,aqua)
  note(d,['Frame 37 is between keyframes.','We want the same first and last frame','in every version of this cut.'])
 elif section in (2,3,4):
  mode,desc,sub,top,col=[('copy','Cut A','Copy the stream','First visible frame',aqua),('shift','Cut B','Shift the clock','First visible frame',orange),('decoded','Cut C','Trim by frame','First visible frame',aqua)][section-2]
  headline(d,desc,sub,col)
  seq=[a,b,c][section-2]['shown'];u=t-(9+5*(section-2))
  j=round(max(0,u-.68)*FPS)
  fi=seq[min(len(seq)-1,j)]
  frame_panel(img,d,88,490,fi,'SOURCE VIEW',col)
  number(d,561,515,'0'if section==3 else '37',top,col)
  number(d,561,710,'48'if section==4 else '85','Stored packets',cream)
  number(d,561,904,str(len(seq)),'Visible frames',col)
  ribbon(d,1191,fi,mode)
  if section==2:note(d,['37 earlier packets stayed in the file.','The decoder skipped them.'])
  if section==3:note(d,['All 85 frames became visible.','Only the timestamp setting changed','between copies A and B.'])
  if section==4:note(d,['Decode, select frames, save losslessly.','The 48 visible frames matched.'])
 elif section==5:
  headline(d,'36 more cuts.','Which matched?',aqua)
  put(d,91,518,'EXACT VISIBLE FRAMES   /   12 CASES EACH',31,mute,'type')
  for i,(label,num)in enumerate([('Stream copy',6),('Copy + time shift',3),('Decoded trim',12)]):
   y=632+i*212;color=aqua if i==2 else orange
   put(d,88,y,label,48,cream)
   put(d,937,y,f'{num} / 12',46,color,'type',anchor='r')
   for j in range(12):
    x=90+j*71
    on=(j+1)<=num and j*.035+.16*i<=t-24
    rect(d,(x,y+83,x+61,y+145),color if on else '#39545f',9)
  note(d,['Three frame rates. Two start points.','With and without B-frames.','Synthetic patterns, FFmpeg 9.0.2.'])
 else:
  headline(d,'Three checks','before delivery.',aqua)
  for i,(key,amount)in enumerate([('First','37'),('Last','84'),('Count','48')]):
   y=534+i*209
   rect(d,(88,y,946,y+173),'#112d39',24,'#3b5260')
   put(d,120,y+48,key,64,cream)
   put(d,900,y+31,amount,94,aqua,'heavy',anchor='r')
  put(d,88,1234,'Our 24 fps example',41,mute,'type')
  note(d,['Check all three after export.','Other formats and players can differ.'])
 put(d,89,1595,'TELEION LABS    /    SILENT STUDY',26,mute,'type')
 put(d,945,1595,f'{int(t)+1:02d}s   /   35s',26,accent,'type',anchor='r')
 d.line((90,1642,945,1642),fill='#36505e',width=5)
 d.line((90,1642,90+(n+1)*855/END,1642),fill=accent,width=6)
 return img
if __name__=='__main__':
 if sys.argv[1]=='proof':
  board=Image.new('RGB',(4*268,2*476),'#162d3d')
  for i,t in enumerate((0,5,9.3,14.1,16,19.3,26,32)):
   img=render(int(FPS*t)).resize((268,476),Image.Resampling.LANCZOS)
   board.paste(img,((i%4)*268,(i//4)*476))
  board.save('../../cache/edits/story.jpg',quality=92)
 else:
  p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-an','-c:v','libx264','-threads','3','-crf','17','-preset','veryfast','-g','48','-pix_fmt','yuv420p','-movflags','+faststart','Frame-37.mp4'],stdin=subprocess.PIPE)
  for n in range(END):p.stdin.write(render(n).tobytes())
  p.stdin.close()
  if p.wait():raise RuntimeError('encoder')
