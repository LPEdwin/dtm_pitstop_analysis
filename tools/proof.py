from sheets import *
proof=Path('timing')
proof.mkdir(exist_ok=True)
stack=[]
for line in Path('tools/times.txt').read_text().splitlines():
 n,car,stop,value,sec=line.split()
 output=proof/f'r{n}-{car}-{stop}.png'
 if not output.exists():
  subprocess.run(['ffmpeg','-v','error','-ss',sec,'-i',path(n),'-frames:v','1',str(output)],check=True)
 im=Image.open(output)
 stack.append((f'{n} / {car} / {value}',im.crop((14,24,139,337)).resize((177,443))))
sheet(stack,'proof',177,443,8,2)
