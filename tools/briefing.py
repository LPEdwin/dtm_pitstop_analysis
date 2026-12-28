"""Render the offline debrief from the cut broadcasts, retaining the source framing."""
from PIL import Image,ImageDraw,ImageFont
import subprocess as sp
from pathlib import Path
import functools,sys
orange='#ff833b';fg='#f5f6f7';muted='#abb8c4';bg='#10151b';teal='#7de4ce'
@functools.lru_cache(None)
def font(size,f):return ImageFont.truetype(f+'.ttf',size)
def put(d,x,y,txt,size,color=fg,f='segoeuib',anchor='la'):
 b=d.textbbox((x,y),txt,font=font(size,f),anchor=anchor)
 assert b[0]>=0 and b[2]<=1920,(txt,b)
 d.text((x,y),txt,font=font(size,f),fill=color,anchor=anchor)
# chapter name, source file and in point, source length, playback rate, legend, observation, follow-up
scenes=[
 ('Right-side sequence', [('NUR-R1-25',6.5),('NUR-R2-25-live',11.0)],10,.5,'NÜRBURGRING    /    #25    /    RACE 1 + RACE 2',
 'The gun reaches the right front about 0.7 s later on Sunday.',
 'Both views start 1.5 s before estimated standstill. Check rear completion and travel to the front separately.'),
 ('Release after the wheel change',[('NUR-R2-25-replay',0)],8,.5,'NÜRBURGRING    /    #25    /    RACE 2    /    REPLAY',
 'The gun comes away and the car leaves the box.',
 'The hub is partly hidden. Verify the completion signal, jack drop and release against the team logs.'),
 ('Turn 1 after the stop',[('NUR-R2-25-live',42)],14,1,'NÜRBURGRING    /    #25    /    RACE 2    /    LIVE',
 'Smoke appears under braking and #25 runs into the gravel.',
 'Dörr reports a loose tyre on the radio. The right-front identification comes from reporting. Listen in the live cut.'),
 ('Right rear still in progress',[('ZAN-R2-25-stop1',4.4)],3.9,.25,'ZANDVOORT    /    #25    /    RACE 2    /    STOP 1',
 'The crew is still at the right rear when the camera cuts away.',
 'The timer settles at 9.7 s versus 7.5 s on stop two. Dörr reported a sticking nut. The threads are hidden.'),
 ('Recovery during a long stop',[('ZAN-R2-16-stop2',17.4)],8,.5,'ZANDVOORT    /    #16    /    RACE 2    /    STOP 2',
 'The camera finds #16 about 16 s into a 21.9 s stop.',
 'The team reported a gun change. Time the fault call, spare handover and recheck in practice. The failure is off camera.'),
 ('Time after the drop',[('RBR-R2-25-stop1',7.4)],6.5,.5,'RED BULL RING    /    #25    /    RACE 2    /    STOP 1',
 'A car passes in the fast lane as #25 comes down.',
 'Separate time on the jacks from the wait for a gap. The camera cannot establish when a release was authorised.'),
 ('When the TV clock stops',[('LAU-R2-25-stop2',10.4)],6,.5,'LAUSITZRING    /    #25    /    RACE 2    /    STOP 2',
 'The TV clock stops about 2.7 s before #25 visibly moves.',
 'Watch behind #19. The McLaren joins behind #10. Only team data can separate a traffic hold from other delays.'),
 ('Left front at the same clock reading',[('OSC-R2-25-stop2',4.9),('OSC-R2-16-stop2',7.4)],6.7,.5,'OSCHERSLEBEN    /    RACE 2    /    STOP 2    /    CROPPED',
 'At 7.5 s, a mechanic is still crouched at the left front on #16.',
 'Look on the right of each picture. Check when each corner finished before assigning the 1.2 s difference.')]
def stream(name,start,length,speed,w,h):
 c=['ffmpeg','-v','error','-threads','2','-ss',str(start),'-i','clips/'+name+'.mp4','-vf',f'fps={min(60,30/speed)},scale={w}:{h}:flags=lanczos','-frames:v',str(round(length*min(60,30/speed))),'-pix_fmt','rgb24','-f','rawvideo','-']
 return sp.Popen(c,stdout=sp.PIPE)
def build(test):
 if not test:
  p=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-threads','6','-pix_fmt','yuv420p','-g','30','-crf','18','-movflags','+faststart','work/debrief-next.mp4'],stdin=sp.PIPE)
 for i,(title,src,secs,speed,legend,obs,check) in enumerate(scenes):
  print(title,flush=True)
  split=len(src)>1
  zoom=src[0][0]=='LAU-R2-25-stop2'
  osc=src[0][0]=='OSC-R2-25-stop2'
  w,h=(944,531) if split else (1344,756)
  x,y=(12,225) if split else (288,112)
  if zoom or osc:w,h=1920,1080
  base=Image.new('RGB',(1920,1080),bg);d=ImageDraw.Draw(base)
  d.rectangle((0,0,9,1080),fill=orange)
  put(d,48,18,f'DÖRR MOTORSPORT    /    DTM 2026     +     {legend}',23,orange,'consolab')
  put(d,48,43,title,41)
  put(d,1872,22,f'{i+1:02}   /   {len(scenes):02}',25,muted,'consolab','ra')
  put(d,1872,53,f'{speed:g}×    /    VIDEO ONLY',26,fg,'consolab','ra')
  if split and not osc:
   for j,txt in enumerate(['SATURDAY   /   RACE 1','SUNDAY   /   RACE 2']):
    put(d,48+j*952,161,txt,29,[teal,orange][j],'consolab')
   put(d,48,794,'ELAPSED FROM ESTIMATED STANDSTILL',27,muted,'consolab')
   put(d,1872,794,'BROADCAST CLOCK OVERRUN ON SATURDAY',25,muted,'consolab','ra')
  if osc:
   for j,txt in enumerate(['#25   /   BEN DÖRR','#16   /   TIMO GLOCK']):
    put(d,48+j*952,140,txt,30,[teal,orange][j],'consolab')
   put(d,48,808,'ALIGNED TO RUNNING TV CLOCKS',25,muted,'consolab')
   put(d,1872,808,'LEFT FRONT   /   RIGHT OF PICTURE',25,muted,'consolab','ra')
  if zoom:
   put(d,48,125,'LIVE PICTURE   /   #25 BEHIND #19',25,muted,'consolab')
   put(d,1230,125,'#25   /   ENLARGED',25,orange,'consolab')
   put(d,1230,571,'TIMING TOWER   /   DRR',25,muted,'consolab')
   put(d,1230,735,'CLOCK HOLDS AT 10.0 s',27,orange,'consolab')
   put(d,1230,789,'10.0 s on TV   /   7.0 s field median',24,fg,'consolab')
  d.line((48,887,1872,887),fill='#3a4651',width=2)
  put(d,48,901,obs,39)
  put(d,48,966,check,28,muted,'segoeui')
  put(d,48,1032,'SOURCE   /   DTM OFFICIAL RACE BROADCASTS                                         ENGINEERING REVIEW     •     2026',21,orange,'consolab')
  frames=int(round(secs/speed*30))
  players=[stream(n,t,secs,speed,w,h) for n,t in src]
  for k in range(frames):
   if speed==.25 and k%2:
    if not test:p.stdin.write(img.tobytes())
    continue
   img=base.copy();d=ImageDraw.Draw(img)
   for j,player in enumerate(players):
    b=player.stdout.read(w*h*3)
    assert len(b)==w*h*3,(title,k)
    frame=Image.frombytes('RGB',(w,h),b)
    if osc:
     # Follow the pan. The matching live timing row is from this same frame.
     tx=12+j*952
     z=k*speed/30
     center=round(1145-min(z/4.7,1)*213) if j==0 else round(1440-min(z/6.7,1)*190)
     cy=round(455-min(z/4,1)*60) if j==0 else 429
     frame_width=584 if j==0 else 736
     bx,by=center-frame_width//2,cy-frame_width//4
     img.paste(frame.crop((bx,by,bx+frame_width,by+frame_width//2)).resize((944,472),Image.Resampling.LANCZOS),(tx,206))
     ry=[880,747][j]
     img.paste(frame.crop((48,ry-17,388,ry+17)).resize((680,68),Image.Resampling.LANCZOS),(tx+132,700))
    elif zoom:
     img.paste(frame.resize((1152,648),Image.Resampling.BILINEAR),(48,180))
     bx,by=1280,135
     img.paste(frame.crop((bx,by,bx+640,by+360)),(1230,180))
     d.rectangle((48+round(bx*.6),180+round(by*.6),1199,180+round((by+360)*.6)),outline=orange,width=4)
     img.paste(frame.crop((48,828,388,870)).resize((640,79),Image.Resampling.LANCZOS),(1230,615))
    else:
     img.paste(frame,(x+j*(w+8),y))
   if split and not osc:put(d,972,781,f'{(k*speed/30-1.5):+.1f} s',46,fg,'consolab','ma')
   d.rectangle((10,1072,10+int(1910*(i+(k+1)/frames)/len(scenes)),1080),fill=orange)
   if k==frames//2:img.resize((960,540)).save(f'work/frames/preview{i}.jpg',quality=90)
   if not test:p.stdin.write(img.tobytes())
  for player in players: assert player.wait()==0
 if not test:
  p.stdin.close();assert p.wait()==0
  Path('work/debrief-next.mp4').replace('Pit-stop-debrief.mp4')
if __name__=='__main__':build('test' in sys.argv)
