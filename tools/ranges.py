"""Fetch only the video fragments that overlap selected broadcast intervals."""
from sheets import ids
import sys,struct,requests,yt_dlp,subprocess,json
from pathlib import Path
def download(n,windows,audio=False):
 with yt_dlp.YoutubeDL({'quiet':True,'no_warnings':True,'format':'140' if audio else '299/137','cachedir':False}) as y:
  v=y.extract_info('https://www.youtube.com/watch?v='+ids[n-1],download=False)
 print(n,v.get("fps"),v["filesize"],v['title'],flush=True)
 with requests.Session() as session:
  def get(a,b):
   for j in range(4):
    try:
     with session.get(v['url'],headers={'Range':f'bytes={a}-{b-1}'},stream=True,timeout=30) as r:
      assert r.status_code==206,r.status_code
      assert r.headers.get('Content-Range','').startswith(f'bytes {a}-{b-1}/'),r.headers.get('Content-Range','missing')
      data=r.content
      assert len(data)==b-a,len(data)
      return data
    except Exception as err:
     print(type(err).__name__, err if isinstance(err,AssertionError) else '',a,b,flush=True)
     if j==3:raise RuntimeError('range download failed') from None
  b=get(0,65536)
  p=b.index(b'sidx')-4
  length,typ,version,track,scale=struct.unpack_from('>I4sIII',b,p)
  assert version==0
  ts,delta,_,count=struct.unpack_from('>IIHH',b,p+20)
  byte=p+length+delta
  index=[]
  for i in range(count):
   size,ticks,flags=struct.unpack_from('>III',b,p+32+12*i)
   index.append((ts/scale,(ts+ticks)/scale,byte,byte+size))
   byte+=size;ts+=ticks
  for s,e in windows:
   segs=[t for t in index if t[1]>s-1 and t[0]<e+1]
   a=segs[0][2];z=segs[-1][3]
   name=Path(f'work/raw/r{n}_{s}.mp4')
   if audio:name=name.with_suffix('.m4a')
   print(name,segs[0][0],segs[-1][1],z-a,flush=True)
   with name.with_suffix('.part').open('wb') as f:
    f.write(b[:p])
    for i in range(a,z,8_000_000):f.write(get(i,min(i+8_000_000,z)))
   name.with_suffix('.part').replace(name)
   probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=width,height,r_frame_rate,start_time,duration','-of','json',name]))['streams'][0]
   print(probe,flush=True)
   assert abs(float(probe['start_time'])-segs[0][0])<0.25
if __name__=='__main__':
 for arg in sys.argv[1:]:
  n,*times=arg.split(':')
  download(int(n),[tuple(map(int,t.split('-'))) for t in times])
