"""Recover the actual clock at full broadcast resolution. Reuse local DASH media first."""
from ranges import download
from pathlib import Path
from subprocess import check_output,run
from PIL import Image,ImageDraw,ImageFont
import json
from concurrent.futures import ThreadPoolExecutor
lines=[l.split() for l in Path('tools/times.txt').read_text().splitlines() if l.strip()]
def process(n):
 def match():
  bounds=[]
  for f in Path('work/raw').glob(f'r{n}_*.mp4'):
   ts=list(map(float, check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts_time','-of','csv=p=0',f]).splitlines()))
   if ts: bounds.append((min(ts),max(ts),f))
  requests=[]
  for num,c,s,x,t in lines:
   if n!=int(num):continue
   name=Path('timing')/f'r{n}-{c}-{s}.jpg'
   if name.exists(): continue
   t=int(t)
   for a,b,f in bounds:
    if a<=t and t<=b:
     run(['ffmpeg','-nostdin','-v','error','-threads','2','-ss',str(t-a),'-i',f,'-frames:v','1','-q:v','1',str(name)],check=True)
     break
   if not name.exists(): requests.append((t,t+1))
  return requests
 missing=match()
 if missing:
  download(n,missing)
  assert not match()
 print('Race',n,'complete',flush=True)
if __name__=='__main__':
 import time,sys
 def retry(n):
  for j in range(3):
   try:
    process(n)
    return
   except Exception as e:
    print(n,type(e).__name__,flush=True)
    time.sleep(1+j)
  print('Review missing images for',n,flush=True)
 for n in (list(map(int,sys.argv[1:])) or range(1,17)):
  retry(n)
