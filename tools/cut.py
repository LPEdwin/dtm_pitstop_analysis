"""Frame-aligned H.264 cuts with the race broadcast sound retained."""
from pathlib import Path
import subprocess as sp, json,sys
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',f]))['streams'][0]
def cut(name,raw,start,end,poster):
 v=Path('work/raw/'+raw+'.mp4')
 a=v.with_suffix('.m4a')
 dest=Path('clips/'+name+'.mp4')
 thumb=Path('stills/'+name+'.jpg')
 thumb.parent.mkdir(exist_ok=True)
 if not dest.exists():
  print(name,start,end,flush=True)
  video=probe(v)
  assert video['r_frame_rate']=='60/1'
  opts=['ffmpeg','-v','error','-y']
  for f in [v,a]:
   offset=start-float(probe(f)['start_time'])
   assert offset>=0
   opts+=['-ss',f'{offset:.6f}','-i',str(f)]
  sp.run(opts+['-t',str(round(end-start,5)),'-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads','6','-crf','17','-preset','veryfast','-g','30','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',dest],check=True)
  assert abs(float(probe(dest)['duration'])-(end-start))<.035
 sp.run(['ffmpeg','-v','error','-y','-ss',str(poster-start),'-i',dest,'-frames:v','1','-q:v','2','-vf','scale=1280:-2',thumb],check=True)
if __name__=='__main__':
 for line in Path('tools/cuts.txt').read_text().splitlines():
  if not line.strip():continue
  name,raw,*times=line.split()
  if len(sys.argv)==1 or name in sys.argv[1:]:cut(name,raw,*map(float,times))
