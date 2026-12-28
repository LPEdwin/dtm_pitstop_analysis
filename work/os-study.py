import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype("consolab.ttf",18)
a=Image.new("RGB",(4*340,10*158),"#161616")
for c,anchor,k in [(25,1.4,0),(16,3.9,1)]:
 v=cv2.VideoCapture(f'clips/OSC-R2-{c}-stop2.mp4')
 v.set(1,round((anchor+1.5)*60))
 for j in range(20):
  t=1.5+j*.4
  _,frame=v.read()
  for i in range(23):v.grab()
  im=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
  if k==0: cx=int(np.interp(t,[1.5,3.5,5.5,7.5,9.1],[1250,1120,1040,940,920]))+92;cy=int(np.interp(t,[1.5,5.5,8],[490,450,425]))
  else: cx=int(np.interp(t,[1.5,3.5,5.5,7.5,9.1],[1500,1440,1410,1340,1260]))+142;cy=int(np.interp(t,[1.5,5.5,8],[490,471,443]))
  w=170 if k==0 else 210
  b=im.crop((cx-w,cy-int(w*.46),cx+w,cy+int(w*.46))).resize((338,156))
  ImageDraw.Draw(b).text((2,0),f'#{c} {t:.1f}',font=font,fill='#ffb700',stroke_width=2,stroke_fill='black')
  a.paste(b,((2*(j//10)+k)*340,(j%10)*158))
a.save('work/frames/os-study.jpg',quality=94)
