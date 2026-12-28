import cv2,numpy as np
from pathlib import Path
for car,t0,ref,recta,rectb in [(25,1.4,8.4,(927,426,78,50),(1059,363,88,31)),(16,3.9,12.15,(1264,452,124,69),(1481,310,167,47))]:
 v=cv2.VideoCapture(f'clips/OSC-R2-{car}-stop2.mp4')
 v.set(1,round(ref*60));_,frame=v.read()
 base=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
 v.set(1,round((ref-1.0)*60))
 def match(im,box):
  x,y,w,h=box
  a=base[y:y+h,x:x+w]
  crop=im[y-80:y+h+80,x-185:x+w+185]
  _,score,_,(x1,y1)=cv2.minMaxLoc(cv2.matchTemplate(crop,a,cv2.TM_CCOEFF_NORMED))
  return x1-185,y1-80,score
 for j in range(121):
  _,frame=v.read()
  if j%3:continue
  t=ref-1+j/60
  f=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
  ax,ay,ac=match(f,recta);bx,by,bc=match(f,rectb)
  print(car,round(t,2),round(t-t0,2),ax,ay,bx,by,ax-bx,ay-by,round(ac,2),round(bc,2))
