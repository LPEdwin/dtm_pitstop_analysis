from pathlib import Path
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont
ids=["HSAN8KrhsVA","A0c6vEDiPwc","JkwB-3eHKQE","6K8PFMLg7r4","nORX24Mh4B8","AT1zxKiPSGY","ncRJ8QY1ku4","wyOFWYWqIOk","jYceoFDB2cM","Jn2qFNSgMZU","lt14_IQ4Ai0","DuyAZWdBoLs","XhjM0USrcf0","6ZaHRP2BHd8","wqtC7KJ_0PI","-LR3GRQrFjg"]
def path(n):
 if str(n).isnumeric():
  key=ids[int(n)-1]
  return next(Path('replays').glob(f'*_{key}.mp4'),Path('work/raw')/(key+'.134.mp4'))
 if n=='C':return Path('work/raw/TPZGFldqKD4.299.mp4')
 if n=='H':return Path('work/raw/R6qxMa3OlwI.mp4')
 return Path(n)
def frames(fn,s,e,dt,w,h):
 c=['ffmpeg','-loglevel','error','-ss',str(s),'-threads','4','-i',str(fn),'-t',str(e-s),'-vf',f'fps=1/{dt}:round=up,scale={w}:{h}:flags=bilinear','-f','rawvideo','-pix_fmt','rgb24','-']
 if dt>=15:c[3:3]=['-skip_frame','nokey']
 with subprocess.Popen(c,stdout=subprocess.PIPE) as p:
  i=0
  while data:=p.stdout.read(w*h*3):
   yield s+i*dt,Image.frombytes('RGB',(w,h),data)
   i+=1
def sheet(items,out,w,h,cols,rows,labels=True):
 font=ImageFont.truetype('consolab.ttf',max(12,min(18,int(w/15))))
 for i,(t,im) in enumerate(items):
  j=i%(cols*rows)
  if j==0:canvas=Image.new('RGB',(w*cols,h*rows));d=ImageDraw.Draw(canvas)
  x=j%cols*w;y=j//cols*h
  canvas.paste(im,(x,y))
  if labels:
   txt=str(round(t,3)) if isinstance(t,float) else str(t)
   d.text((x+1,y+h-2),txt,font=font,anchor='ld',stroke_width=2,stroke_fill='black',fill='yellow')
  if j==cols*rows-1 or i==len(items)-1:canvas.crop((0,0,w*cols,(j//cols+1)*h)).save(f'work/frames/{out}_{i//(cols*rows)}.jpg',quality=90)
if __name__=='__main__':
 n,s,e,dt,w,cols,rows,out=sys.argv[1:]
 w=int(w);h=round(w*9/16)
 sheet(list(frames(path(n),float(s),float(e),float(dt),w,h)),out,w,h,int(cols),int(rows))
