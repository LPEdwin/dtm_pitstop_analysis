"""Visual check. Align moving tower rows at five offsets from the selected TV clock."""
from screen import *
import json
rows=json.loads(Path('tools/rows.json').read_text())
font=ImageFont.truetype('consolab.ttf',16)
pic=Image.new('RGB',(1010,44*33),'#151515')
d=ImageDraw.Draw(pic)
for i,t in enumerate([-2,-1,0,1,2]):
 d.text((112+178*i,1),str(t),fill='white',font=font)
for idx,line in enumerate(Path('tools/times.txt').read_text().splitlines()):
 n,c,s,x,t=line.split()
 key=f'r{n}-{c}-{s}'
 y0=(idx+1)*33
 d.text((1,y0+3),key+' '+x,fill='#ff8833',font=font)
 tmp=dict(tasks)['GLO' if c=='16' else 'DRR']
 for j,(_,img) in enumerate(frames(path(n),int(t)-2,int(t)+3,1,640,360)):
  g=np.array(img.convert('L'))
  score=cv2.matchTemplate(g[:,30:49],tmp,cv2.TM_CCOEFF_NORMED).ravel()
  j0=int(score.argmax())
  if abs((j0*3+15)-rows[key])>60 and score[rows[key]//3-5]>.45:j0=rows[key]//3-5
  pic.paste(img.crop((28,j0-2,116,j0+12)).resize((176,28)),(120+178*j,y0))
pic.save('work/frames/steady.png')
