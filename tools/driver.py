from screen import *
n,k,s,e,dt=sys.argv[1:]
tmp=dict(tasks)[k];items=[]
for t,im in frames(path(n),int(s),int(e),int(dt),640,360):
 a=np.array(im.convert('L'))
 score=cv2.matchTemplate(a[:,30:49],tmp,cv2.TM_CCOEFF_NORMED).ravel()
 j=int(score.argmax())
 if max(score)<0.7:continue
 out=Image.new('RGB',(222,23))
 out.paste(im.crop((15,j-2,130,j+12)).resize((182,23)),(40,0))
 items.append((t,out))
if items:sheet(items,'driver'+n+k,222,23,6,40)
