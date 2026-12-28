from sheets import *
def groups(n):
 rows=Path(f'work/r{n}.txt').read_text().splitlines()
 for k in ('DRR','GLO'):
  current=[]
  for i,line in enumerate(rows):
   driver,t,j,c,p=line.split()
   if driver!=k or float(p)<0.73 or float(c)<0.75:continue
   if current and int(t)-current[-1][0]>15:
    if len(current)>=3:yield k,current
    current=[]
   current.append((int(t),i))
  if len(current)>=3:yield k,current
for n in sys.argv[1:]:
 rows=[];pics={}
 for k,g in groups(n):
  print(n,k,g[0][0],g[-1][0],len(g))
  if len(g)>18:
   g=[g[j] for j in sorted(set([0,len(g)-1,len(g)-2]+list(range(2,len(g),max(2,len(g)//13)))))]
  for t,i in g:
   if not i//250 in pics:pics[i//250]=Image.open(f'work/frames/rows{n}_{i//250}.jpg')
   x=i%5*285;y=i%250//5*24
   rows.append(('',pics[i//250].crop((x,y,x+250,y+24))))
  rows.extend([('',Image.new('RGB',(250,24),'#343040'))]*(-len(rows)%6))
 if rows:sheet(rows,'sel'+n,250,24,6,60,False)
