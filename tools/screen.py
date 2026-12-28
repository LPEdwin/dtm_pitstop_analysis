"""Identify candidate on-screen pit clocks. Review each match visually."""
from sheets import *
import numpy as np, cv2, time
def lum(a):
 return cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
gl=lum(cv2.imread('work/gl.png'))
dr=lum(cv2.imread('work/dr.png'))
tasks=[('DRR',dr[63:73,30:49]),('GLO',gl[221:231,30:49])]
pit=gl[221:231,80:94]
def scan(n):
 out=Path(f'work/r{n}.txt')
 if out.exists():return
 print('scan',n,flush=True)
 start=800
 c=['ffmpeg','-loglevel','error','-ss',str(start),'-threads','5','-skip_frame','noref','-i',str(path(n)),'-vf','fps=1:round=up,crop=154:330:0:0,format=gray','-f','rawvideo','-']
 hits=[];pics=[]
 with subprocess.Popen(c,stdout=subprocess.PIPE) as p:
  t=start
  while data:=p.stdout.read(154*330):
   g=np.frombuffer(data,dtype='uint8').reshape((330,154))
   ps=cv2.matchTemplate(g[:,80:94],pit,cv2.TM_CCOEFF_NORMED).ravel()
   for label,tmp in tasks:
    score=cv2.matchTemplate(g[:,30:49],tmp,cv2.TM_CCOEFF_NORMED).ravel()
    j=score.argmax()
    if score[j]<0.60 or j<34:continue
    pt=ps[j-1:j+2].max()
    if pt<0.44 or g[j:j+10,82:92].mean()<110:continue
    hits.append(f'{label} {t} {j} {score[j]:.2f} {pt:.2f}')
    im=Image.fromarray(g[j-1:j+11,16:136]).resize((240,24))
    pics.append((t,im))
   t+=1
 if p.returncode:raise ValueError(n)
 if pics:
  labels=[(str(t),Image.new('RGB',(285,24))) for t,im in pics]
  for (_,p),(_,im) in zip(labels,pics):p.paste(im,(45,0))
  sheet(labels,f'rows{n}',285,24,5,50)
 out.write_text('\n'.join(hits))
 print(n,len(hits),flush=True)
if __name__=='__main__':
 for n in sys.argv[1:]:
  if path(n).exists():scan(n)
