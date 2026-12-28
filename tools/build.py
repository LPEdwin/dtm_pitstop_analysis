"""Build the portable review, evidence tables and source manifest from the checked readings."""
from pathlib import Path
from statistics import median
from csv import DictWriter
import json
import subprocess
from sheets import ids,path
from decimal import Decimal as D

venues=['Red Bull Ring','Zandvoort','Lausitzring','Norisring','Oschersleben','Nürburgring','Sachsenring','Hockenheimring']
def track(n):return venues[(n-1)//2]
def race(n):return 2-n%2
def watch(n,t=0):return 'https://www.youtube.com/watch?v='+ids[n-1]+(f'&t={int(t)}s' if t else '')
def clock(t):return f'{int(t)//3600:02}:{int(t)%3600//60:02}:{int(t)%60:02}'+(f'{t%1:.1f}'[1:] if t%1 else '')
def read(name):return [l.split() for l in Path(f'tools/{name}.txt').read_text(encoding='utf-8').splitlines() if l.strip()]
def table(name,rows):
 with open(name+'.csv','w',encoding='utf-8-sig',newline='') as f:
  w=DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def media(p):
 assert Path(p).is_file() and Path(p).stat().st_size>1000,p
 return p
def f(x):return None if x is None else float(x)

fields={};field_csv=[]
for n,s,t,*values in read('bench'):
 n,t=int(n),int(t)
 vals=[D(x)/D(10) for x in values];m=median(vals)
 p=media(f'stills/grid-r{n}_{t}.jpg')
 fields[n,s]=dict(img=p,url=watch(n,t),values=list(map(float,vals)),median=f(m),at=clock(t))
 field_csv.append(dict(round=(n+1)//2,circuit=track(n),race=race(n),stop=s,others_n=len(vals),median_s=m,other_times_s_in_graphic_order=' | '.join(f'{v:.1f}' for v in vals),broadcast_at=clock(t),source=watch(n,t),proof=p))
table('field-times',field_csv)
clips=[];bytime={};clip_csv=[]
for key,raw,a,b,p in read('cuts'):
 n=int(raw.split('_')[0][1:]);a,b=map(float,(a,b))
 c=key.split('-')[2];s='2' if key.endswith('stop2') else '1'
 vid=media('clips/'+key+'.mp4')
 item=dict(id=key,n=n,car=c,stop=s,track=track(n),race=race(n),src=vid,poster=media('stills/'+key+'.jpg'),duration=round(b-a,2),start=clock(a),end=clock(b),url=watch(n,a))
 clips.append(item)
 bytime.setdefault((n,c,s),[]).append(key)
 clip_csv.append(dict(clip=vid,circuit=track(n),race=race(n),car=c,driver='Timo Glock' if c=='16' else 'Ben Dörr',stop=s,view='replay' if 'replay' in key else 'live',broadcast_in=clock(a),broadcast_out=clock(b),length_s=item['duration'],source=watch(n,a)))
table('clip-index',clip_csv)
times=[];tv_csv=[]
rows_y=json.loads(Path('tools/rows.json').read_text())
for num,c,s,val,sec in read('times'):
 n,t=int(num),int(sec)
 kind='context' if s=='X' else 'estimate' if val.startswith('~') else 'tv'
 x=D(val.lstrip('~'))
 calc=fields.get((n,s)) if kind=='tv' else None
 count=len(calc['values']) if calc else None
 m=calc['median'] if calc else None; gap=round(f(x)-m,3) if calc else None
 key=f'r{n}-{c}-{s}'
 img=media('timing/'+key+'.jpg')
 files=bytime.get((n,c,s),[])
 row=dict(id=key,n=n,track=track(n),race=race(n),car=c,stop=s,kind=kind,value=f(x),gap=gap,median=m,count=count,img=img,url=watch(n,t),at=clock(t),clips=files,grid=f'{n}.{s}' if calc else None)
 row['y']=rows_y[key]
 times.append(row)
 tv_csv.append(dict(round=(n+1)//2,circuit=track(n),race=race(n),car=c,driver='Timo Glock' if c=='16' else 'Ben Dörr',stop=s if s!='X' else '',basis={'context':'separate context','estimate':'video estimate only','tv':'TV graphic'}[kind],duration_s=x,other_cars_n=count,median_others_s=m,delta_to_median_s=gap,broadcast_at=clock(t),source=watch(n,t),proof=img,field_proof=calc and calc['img'],clip=' | '.join('clips/'+i+'.mp4' for i in files)))
table('stop-times',tv_csv)
# Empty practice template. Times are seconds relative to standstill on each run.
marks=['rear_crew_ready','rear_tyre_clear','rear_wheel_off','rear_gun_clear',
       'rear_confirmed','first_front_contact','front_confirmed']
columns=[side+'_'+mark+'_s' for side in ['left','right'] for mark in marks]
columns+=['drop_s','lane_clear_s','release_call_s','first_movement_s',
          'confirmation_missing','rechecks','traffic_hold','equipment_fault','notes']
practice=[dict(car=car,pair=pair,stop=stop,trial='Baseline',crew='',setup='',
               **dict.fromkeys(columns,'')) for car in ('16','25')
          for pair in range(1,11) for stop in (1,2)]
if not Path('practice-log.csv').exists():table('practice-log',practice)
sources=[];inventory=[]
raw=Path('work/streams.txt').read_text(encoding='utf-8-sig').splitlines()
for n,k in enumerate(ids,1):
 title=next(l for l in raw if l.startswith(k+' ')).split(' ',2)
 sources.append(dict(circuit=track(n),race=race(n),broadcast=watch(n),duration=title[1],official_title=title[2],readings=sum(1 for r in times if r['n']==n),cuts=sum(1 for r in clips if r['n']==n)))
 inventory.append({**sources[-1],'local_video_only_360p':media(path(n).as_posix())})
table('broadcasts',sources)
table('work/full-race-index',inventory)
gaps=[r['gap'] for r in times if r['gap'] is not None]
base=[r['gap'] for r in times if r['gap'] is not None and r['id'] not in ['r4-25-1','r4-16-2','r12-25-1']]
assert (len(times),len(gaps),len(fields),sum(x>0 for x in gaps),median(gaps),sum(x>=1 for x in gaps),sum(x>=2 for x in gaps))==(41,27,15,23,.9,12,8)
assert len(base)==24 and sum(x>0 for x in base)==20 and round(median(base),3)==.525
paired=[[r['gap'] for r in times if r['n']==n and r['stop']==s and r['gap'] is not None] for n,s in fields]
assert (sum(len(g)==2 for g in paired),sum(len(g)==2 and min(g)>0 for g in paired))==(12,9)
for car,count,slower in [('16',13,11),('25',14,12)]:
 personal=[r['gap'] for r in times if r['car']==car and r['gap'] is not None]
 assert len(personal)==count and sum(v>0 for v in personal)==slower
assert len(clips)==14 and len(bytime)==13
gl={r['n']:r['value'] for r in times if r['race']==2 and r['car']=='16' and r['stop']=='1'}
diff={r['n']:round(r['value']-gl[r['n']],1) for r in times if r['car']=='16' and r['stop']=='2' and r['n'] in gl}
assert len(diff)==7 and median(diff.values())==1.9 and sum(t>0 for t in diff.values())==6 and sum(t>0 for i,t in diff.items() if i!=4)==5
by_window={(r['n'],r['stop']):r['gap'] for r in times if r['car']=='16' and r['gap'] is not None}
changes={n:round(by_window[n,'2']-by_window[n,'1'],2) for n in diff
         if (n,'1') in by_window and (n,'2') in by_window}
assert changes=={2:1.9,4:12.8,6:1.9,16:0.5}
assert sorted(base)[11:13]==[.5,.55]
for c in clips:
 c['timing']=next(r['id'] for r in times if (r['n'],r['car'],r['stop'])==(c['n'],c['car'],c['stop']))
brief=dict(id='debrief',track='Season debrief',race='',stop='',car='',poster=media('stills/debrief.jpg'),src=media('Pit-stop-debrief.mp4'),duration=120)
data=dict(clips=[brief]+clips,times=times,fields={f'{n}.{s}':g for (n,s),g in fields.items()},broadcasts=sources)
def load(p):return Path('tools/'+p).read_text(encoding='utf-8')
notes=json.loads(subprocess.run(['node','-'],input=(load('notes.js')+'\nconsole.log(JSON.stringify(notes))\n').encode('utf-8'),stdout=subprocess.PIPE,check=True).stdout)
cue_rows=[]
for c in data['clips']:
 key=c['id']
 if key!='debrief':
  h,m,s=map(float,c['start'].split(':'))
  start=h*3600+m*60+s
 for k,(stamp,mark) in enumerate(notes[key]['cues'],1):
  assert 0<=stamp<c['duration']
  source_time=round(start+stamp,2) if key!='debrief' else None
  def hhmmss(t):
   return f'{int(t)//3600:02}:{int(t)%3600//60:02}:{t%60:05.2f}'
  cue_rows.append(dict(file=c['src'],mark=k,label=mark,clip_seconds=stamp,clip_time=hhmmss(stamp),broadcast_time=hhmmss(source_time) if source_time is not None else '',broadcast_url=watch(c['n'],source_time) if source_time is not None else '',car=c['car'],circuit=c['track'],race=c['race'],stop=c['stop'],view=notes[key]['tag']))
table('review-cues',cue_rows)
print(len(cue_rows),'cues')
styles='\n'.join(load(p) for p in ['review.css','mobile.css','findings.css'])
scripts='\n'.join(load(p) for p in ['review.js','timing.js','findings.js'])
output=load('report.html').replace('/*STYLE*/',styles).replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':'))).replace('/*NOTES*/',load('notes.js')).replace('/*APP*/',scripts)
Path('index.html').write_text(output,encoding='utf-8')
print(f'{len(output)} chars • {len(times)} records • {len(gaps)} matched • {len(clips)} cuts • {len(fields)} tables')
