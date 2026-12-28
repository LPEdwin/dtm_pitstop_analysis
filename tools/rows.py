"""Locate and verify each timing tower reading in the full-size source still."""
from screen import *
import json
rows={}
pic=Image.new('RGB',(456*3,14*63),'#1c1e23')
d=ImageDraw.Draw(pic)
font=ImageFont.truetype('consolab.ttf',17)
for idx,line in enumerate(Path('tools/times.txt').read_text().splitlines()):
 n,c,s,x,t=line.split()
 key=f'r{n}-{c}-{s}'
 img=Image.open(f'timing/{key}.jpg')
 assert img.size==(1920,1080)
 g=np.array(img.convert('L').resize((640,360)))
 tmp=dict(tasks)['GLO' if c=='16' else 'DRR']
 score=cv2.matchTemplate(g[:,30:49],tmp,cv2.TM_CCOEFF_NORMED).ravel()
 j=int(score.argmax())
 y=712 if key=='r13-25-1' else j*3+15 # onboard picture shifts the tower
 rows[key]=y
 x0=idx//14*456;y0=idx%14*63
 d.text((x0+2,y0+10),key,fill='white',font=font)
 d.text((x0+2,y0+31),x,fill='#ff8833',font=font)
 pic.paste(img.crop((48,y-26,393,y+26)),(x0+107,y0+2))
pic.save('work/frames/all_41.png')
Path('tools/rows.json').write_text(json.dumps(rows))
