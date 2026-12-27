"""An original animated technical figure. 720 design units, 1080 output pixels."""
from math import cos,sin,pi,sqrt
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import json,sys,subprocess,csv,os
import numpy as np
os.chdir(Path(__file__).resolve().parent)
D=json.load(open('fields.json'))
results=list(csv.DictReader(open('../../../runs/T01/results.csv')))
assert len(results)==40 and sum(int(r['control_height']) for r in results)==98698
assert all(r['reverse_height']==r['forward_height']=='0' for r in results)
F=24;S=1.5;W,H=1080,1920;N=int(F*18)
DARK='#08191d';WHITE='#f8f6e9';TEAL='#8eebcb';DULL='#adcdc7';GOLD='#ffd289';FAIL='#ff9969'
def scaled(t):return tuple(round(x*S)for x in t)
def xy(x,y):return round(x*S),round(y*S)
def smooth(x):
 v=min(1,max(0,x));return v*v*(3-2*v)
def lerp(A,B,t):return tuple(round(a+(b-a)*t)for a,b in zip(A,B))
@lru_cache(None)
def font(name,size):
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+{'bold':'Arial Bold','serif':'Georgia','mono':'Courier New Bold','body':'Arial','big':'Georgia Bold'}[name]+'.ttf',round(size*S))
def write(draw,x,y,s,size=22,color=WHITE,name='bold',width=610,align='left'):
 f=font(name,size)
 if f.getlength(s)>width*S:
  size=int(width*S*size/f.getlength(s));f=font(name,size)
 if align=='center':x-=f.getlength(s)/(2*S)
 elif align=='right':x-=f.getlength(s)/S
 box=draw.textbbox(xy(x,y),s,font=f,anchor='lt')
 assert box[0]>=0 and box[2]<W and box[3]<H, (s,box)
 draw.text(xy(x,y),s,font=f,anchor='lt',fill=color)
 return size

def panel(d,b,c,outline=None,r=13):
 d.rounded_rectangle(scaled(b),radius=int(r*S),fill=c,outline=outline,width=2)
def line(d,p,col,w=1):
 d.line(scaled(p),fill=col,width=max(1,round(w*S)))
def field():
 yy,xx=np.mgrid[0:H,0:W];m=np.clip(1-((xx-W*.53)/(W*.78))**2-((yy-H*.47)/(H*.54))**2,0,1)
 c=np.stack([7+9*m,21+27*m,27+26*m],axis=2).astype('uint8')
 img=Image.fromarray(c)
 d=ImageDraw.Draw(img)
 for y in range(45,1184,22):
  for x in range(25,720,22):d.point(xy(x,y),fill='#385458')
 return img
bg=field()
def shade(c,q):return tuple(round(max(0,min(255,k*q)))for k in c)
def surface(name):
 data=D[name];h=data['heights'];w=data['water'];verts=[]
 def value(x,z):
  return h[z*64+x] if 0<=x<64 and 0<=z<64 else -4
 def rawH(v):return max(w,v)-w
 for z in range(64):
  for x in range(64):
   v=value(x,z);a=rawH(v)
   if v<w: col=lerp((13,66,88),(62,169,171),max(0,v/(w-1)))
   elif v<=w+1:col=(221,199,144)
   elif v<=w+6:col=lerp((132,189,138),(48,136,103),(a-1)/6)
   elif v<=w+11:col=lerp((37,104,89),(115,123,102),(a-6)/5)
   elif v<=w+14:col=lerp((128,127,110),(173,164,144),(a-11)/3)
   else:col=lerp((210,218,206),(253,249,224),min(1,(a-14)/3))
   if v>=w:
    dx=rawH(value(x-1,z))-rawH(value(x+1,z))
    dz=rawH(value(x,z-1))-rawH(value(x,z+1))
    col=shade(col,max(.52,min(1.18,.93-(dx+dz*.6)*.09)))
   if x%8==0 or z%8==0:col=shade(col,.86)
   nx=rawH(value(x+1,z))if x<63 else -3
   nz=rawH(value(x,z+1))if z<63 else -3
   verts.append((x,z,a,nx,nz,col,shade(col,.49),shade(col,.71)))
 return sorted(verts,key=lambda p:p[0]+p[1])
terrains={k:surface(k) for k in D}
def land(d,name,cx,cy,width,ang,exploded=0,progress=1,reverse=False,showdiff=False):
 c=cos(ang);s=sin(ang);el=.57
 gap=1.95*exploded
 k=width/((64+7*gap)*(c+s))
 ox,oy=cx*S,cy*S
 K=k*S;U=c*K;V=s*K;Y=el*V;Z=el*U;L=.82*K
 for x,z,a,xlow,zlow,col,dark,mid in terrains[name]:
  bx=x//8;bz=z//8;idx=bz*8+bx
  if reverse:idx=63-idx
  if idx>=progress*64:continue
  i=x-32+(bx-3.5)*gap;j=z-32+(bz-3.5)*gap
  px=ox+U*i-V*j;py=oy+Y*i+Z*j
  A=(px,py-a*L);B=(px+U,py+Y-a*L);C=(px+U-V,py+Y+Z-a*L);E=(px-V,py+Z-a*L)
  if gap>.01 and x%8==7:xlow=-2
  if gap>.01 and z%8==7:zlow=-2
  if a>xlow:
   t=L*(a-xlow)
   d.polygon([B,C,(C[0],C[1]+t),(B[0],B[1]+t)],fill=dark)
  if a>zlow:
   t=L*(a-zlow)
   d.polygon([E,C,(C[0],C[1]+t),(E[0],E[1]+t)],fill=mid)
  if showdiff and D['arrival0']['heights'][z*64+x]!=D['arrival1']['heights'][z*64+x]:col=lerp(col,(247,108,74),showdiff)
  d.polygon([A,B,C,E],fill=col)
def footer(d,n):
 write(d,62,1138,'TELEION    /    WORLD STUDIES',17,DULL,'mono')
 write(d,651,1138,'%02d   /   18'%min(18,1+n//F),17,DULL,'mono',align='right')
 line(d,(62,1179,653,1179),'#284652',2)
 line(d,(62,1179,62+591*(n+1)/N,1179),TEAL,4)
def frame(n,variant):
 img=bg.copy();d=ImageDraw.Draw(img);t=n/F
 if t<3:
  write(d,61,113,'WORLDSMITH   /   TERRAIN TEST',19,TEAL,'mono')
  write(d,57,178,'Can loading order',64,WHITE,'serif',595)
  write(d,57,255,'change an island?',65,WHITE,'serif',595)
  angle=.63+.26*smooth(t/3)
  gap=(1.0-.21*smooth(t/3)) if variant=='B' else 0
  land(d,'global0',351,601,625,angle,gap)
  write(d,350,863,'64 tiles   ·   one seed',34,WHITE,'bold',align='center')
  write(d,350,922,'Load them forward, then backward.',25,DULL,'body',align='center')
  for j in range(8):
   for i in range(8):
    x=267+21*i;y=994+j*6
    panel(d,(x,y,x+16,y+3),TEAL if j*8+i<=int(64*min(t/2.65,1)) else '#46636a',r=1)
 elif t<13:
  right=t>=8;time=t-(8 if right else 3);tint=TEAL if right else FAIL
  write(d,60,95,'02   /   SHARED WORLD SEED' if right else '01   /   FAULTY CONTROL',19,tint,'mono')
  write(d,56,139,'Seed by location' if right else 'Seed by arrival',57,WHITE,'serif')
  write(d,60,214,'Each location keeps the same noise.' if right else 'Each arrival gets a different seed.',27,DULL,'body',584)
  phase=min(1,.065+.94*smooth(time/1.25))
  for q in (0,1):
   y=285+q*315
   panel(d,(58,y,639,y+293),'#0b222a','#28484f',17)
   write(d,80,y+22,['FORWARD','REVERSE'][q],18,tint,'mono')
   write(d,80,y+51,['01 → 64','64 → 01'][q],17,DULL,'mono')
   land(d,('global'if right else 'arrival')+str(q),373,y+143,421,.738+.07*sin(time*1.18),0,phase,q==1,(0 if right or not q else .81*smooth((time-2.5)/.6)))
  if time<1.35:write(d,57,930,'Loading %02d / 64'%min(64,int(phase*64)+1),40,WHITE,'bold')
  else:write(d,57,930,('0' if right else '2,508')+' heights changed',43,tint,'bold')
  write(d,60,998,'Alpine   /   seed 7   /   4,096 samples',22,DULL,'mono',581)
  if time>2.5 and not right:write(d,60,1050,'Orange marks changed heights.',23,FAIL,'body')
  elif right and time>1.35:write(d,60,1050,'Both match the full-grid reference.',23,TEAL,'body')
 else:
  write(d,62,109,'RESULT   /   10 SEEDS × 4 THEMES',19,TEAL,'mono')
  write(d,57,163,'40 worlds tested',59,WHITE,'serif')
  write(d,60,239,'163,840 heights compared per method',25,DULL,'body')
  land(d,'global0',352,483,535,.72+.19*smooth((t-13)/5))
  for i,(label,val,tint) in enumerate([('Faulty control','98,698',FAIL),('Shared seed','0',TEAL)]):
   y=715+i*134
   write(d,62,y,label,29,WHITE,'bold')
   write(d,635,y,val,34,tint,'bold',align='right')
   panel(d,(62,y+57,635,y+76),'#294551',r=8)
   if i==0:panel(d,(62,y+57,62+573*98698/163840,y+76),tint,r=8)
   else:line(d,(63,y+52,63,y+80),tint,3)
  write(d,62,985,'Changed heights after reversing tile order.',23,DULL,'body',585)
  write(d,62,1030,'Offline simulation   /   terrain only',20,GOLD,'mono')
 footer(d,n)
 return img
def render(label,start,end):
 opts=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-an','-c:v','libx264','-preset','veryfast','-threads','3','-crf','17','-pix_fmt','yuv420p','-flags','+cgop','-g','48','-bf','0','-movflags','+faststart','../../cache/'+label+'.mp4']
 proc=subprocess.Popen(opts,stdin=subprocess.PIPE)
 for n in range(start,end):proc.stdin.write(frame(n,label).tobytes())
 proc.stdin.close()
 if proc.wait():raise RuntimeError('encode')
if __name__=='__main__':
 if sys.argv[1]=='proof':
  board=Image.new('RGB',(1120,1000))
  for i,(t,letter)in enumerate([(0,'A'),(0,'B'),(3.5,'A'),(5,'A'),(6.4,'A'),(8.55,'A'),(10.7,'A'),(15,'A')]):
   thumb=frame(round(F*t),letter).resize((280,498),Image.Resampling.LANCZOS)
   board.paste(thumb,(i%4*280,i//4*500))
  board.save('../../cache/boards.jpg',quality=90)
 else:
  for v in ('A','B'): render(v,0,F*3)
  render('body',F*3,F*18)
  for v in ('A','B'):
   playlist=Path('../../cache/parts.txt')
   playlist.write_text('file '+v+'.mp4\nfile body.mp4\n')
   subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(playlist),'-c','copy','-movflags','+faststart','Terrain-'+v+'.mp4'],check=True)
