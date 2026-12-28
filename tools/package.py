"""Validate and pack a standalone, relative-path-only review bundle."""
from pathlib import Path
import csv,zipfile,hashlib,subprocess,json
from statistics import median
from decimal import Decimal as D
from PIL import Image
def rows(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
files=[Path(p) for p in ['index.html','Pit-stop-debrief.mp4','clip-index.csv','review-cues.csv','stop-times.csv','field-times.csv','broadcasts.csv','practice-log.csv']]
practice=rows('practice-log.csv')
assert len(practice)==40 and len({(r['car'],r['pair'],r['stop']) for r in practice})==40
assert all(r['first_movement_s']=='' and r['release_call_s']=='' for r in practice)
files+=sorted(Path('clips').glob('*.mp4'))+sorted(Path('timing').glob('*.jpg'))+sorted(Path('stills').glob('*.jpg'))
assert len(set(files))==len(files)
assert len(rows('broadcasts.csv'))==16
assert len(list(Path('clips').glob('*.mp4')))==14
assert len(list(Path('timing').glob('*.jpg')))==41
assert len(list(Path('stills').glob('*.jpg')))==38
assert len(rows('review-cues.csv'))==77
def check_video(p):
 streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams']
 a=streams[0]
 assert a['width']==1920 and a['height']==1080 and a['codec_name']=='h264'
 if p.parent.name=='clips':
  assert a['r_frame_rate']=='60/1' and streams[1]['codec_name']=='aac'
  assert abs(float(a['duration'])-float(streams[1]['duration']))<.05
 else:
  assert len(streams)==1 and a['r_frame_rate']=='30/1' and abs(float(a['duration'])-120)<.02
 return float(a['duration'])
lengths={}
for p in files:
 assert p.is_file() and p.stat().st_size>100,p
 if p.suffix=='.jpg':
  with Image.open(p) as i:i.verify()
 if p.suffix=='.mp4':lengths[p.as_posix()]=check_video(p)
for r in rows('review-cues.csv'):
 assert 0<=float(r['clip_seconds'])<lengths[r['file']]
for r in rows('clip-index.csv'):
 assert abs(lengths[r['clip']]-float(r['length_s']))<.04
 assert (Path('stills')/Path(r['clip']).with_suffix('.jpg').name) in files
bench={}
for r in rows('field-times.csv'):
 values=list(map(D,r['other_times_s_in_graphic_order'].split(' | ')))
 assert len(values)==int(r['others_n'])
 assert median(values)==D(r['median_s'])
 bench[r['circuit'],r['race'],r['stop']]=median(values)
 assert Path(r['proof']) in files
gaps=[]
for r in rows('stop-times.csv'):
 assert Path(r['proof']) in files
 if r['field_proof']:
  assert Path(r['field_proof']) in files
  m=bench[r['circuit'],r['race'],r['stop']]
  delta=D(r['duration_s'])-m
  assert delta==D(r['delta_to_median_s'])
  gaps.append(delta)
for k in ['stills/debrief.jpg','Pit-stop-debrief.mp4','review-cues.csv','clip-index.csv','stop-times.csv','broadcasts.csv','field-times.csv']:
 assert k in Path('index.html').read_text(encoding='utf8')
assert (len(gaps),sum(x>0 for x in gaps),median(gaps),sum(x>=2 for x in gaps))==(27,23,D('.9'),8)
print(len(lengths),'videos',round(sum(lengths.values()),2),'s. Source images and timing calculations verified.',flush=True)
target=Path('Doerr-DTM-2026-review.zip')
tmp=Path('work/review-build.zip')
with zipfile.ZipFile(tmp,'w') as archive:
 for p in files:archive.write(p,p.as_posix(),compress_type=zipfile.ZIP_DEFLATED if p.suffix in ('.csv','.html') else zipfile.ZIP_STORED)
qa=Path('work/portable-check')
with zipfile.ZipFile(tmp,'r') as archive:
 assert len(archive.namelist())==len(files)
 assert archive.testzip() is None
 archive.extractall(qa)
 for p in files:
  assert (qa/p).stat().st_size==p.stat().st_size
  assert hashlib.sha256((qa/p).read_bytes()).digest()==hashlib.sha256(p.read_bytes()).digest()
tmp.replace(target)
print('Verified',len(files),'files in',target,target.stat().st_size,'bytes',flush=True)
