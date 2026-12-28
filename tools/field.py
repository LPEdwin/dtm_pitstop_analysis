from screen import *
tmp=lum(cv2.imread('work/times.png'))[40:48,81:119]
for n in range(1,17):
 if not path(n).exists():continue
 s=1900
 c=['ffmpeg','-loglevel','error','-ss',str(s),'-threads','4','-skip_frame','noref','-i',str(path(n)),'-t','4600','-vf','fps=1/3:round=up,crop=154:308:0:0,format=gray','-f','rawvideo','-']
 hits=[]
 with subprocess.Popen(c,stdout=subprocess.PIPE) as p:
  t=s
  while data:=p.stdout.read(154*308):
   g=np.frombuffer(data,dtype='uint8').reshape((308,154))
   score=cv2.matchTemplate(g[38:50,78:121],tmp,cv2.TM_CCOEFF_NORMED).max()
   if score>.52:hits.append((t,score,Image.fromarray(g[:,:130]).resize((208,493))))
   t+=3
 groups=[]
 for item in hits:
  if not groups or item[0]-groups[-1][-1][0]>45:groups.append([])
  groups[-1].append(item)
 pics=[]
 for group in groups:
  if len(group)<2:continue
  t,score,im=max(group[-4:],key=lambda a:a[1])
  pics.append((t,im));print(n,group[0][0],group[-1][0],round(score,2),flush=True)
 if pics:sheet(pics,'field'+str(n),208,493,6,2)
