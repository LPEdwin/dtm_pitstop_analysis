"""Paired details at common graphic times. Each car and tower row come from one frame."""
import subprocess,json
from pathlib import Path
srcs=[('25',1.4,880),('16',3.9,747)]
# Per-image crop to follow the broadcast pan while retaining both sides of the car.
for car,origin,y in srcs:
 for idx,t in enumerate([5.5,6.5,7.5,8.7]):
  at=round(origin+t,1)
  xx=[745,715,694,668][idx] if car=='25' else [1140,1095,1070,995][idx]
  yy=[276,260,261,260][idx] if car=='25' else [287,256,254,233][idx]
  w=520 if car=='25' else 640
  h=w//2
  # crop only, no interpolation between video frames
  name=f'stills/osc-{car}-{idx}.jpg'
  source=f'clips/OSC-R2-{car}-stop2.mp4'
  cmd=['ffmpeg','-nostdin','-v','error','-y','-ss',str(at),'-i',source,'-filter_complex',
   f'[0:v]split=2[a][b];[a]crop={w}:{h}:{xx}:{yy},scale=680:340:flags=lanczos[p];[b]crop=340:34:48:{y-17},scale=680:68:flags=lanczos[q];[p][q]vstack=inputs=2',
   '-frames:v','1','-q:v','1',name]
  subprocess.run(cmd,check=True)
  print(name,at)
