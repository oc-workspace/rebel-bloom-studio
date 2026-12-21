from pathlib import Path
import subprocess as sp,os,concurrent.futures as cf,sys
os.chdir(Path(__file__).resolve().parents[2])
w=Path('work/v001')
ep='../EP001/'
ff=ep+'work/pilot01/ffmpeg'
def run(*a):
 sp.run([ff,'-hide_banner','-nostdin','-v','error','-y',*map(str,a)],check=True)
def src(i):
 if not isinstance(i,int):return str(i)
 if i>100:return f'animation/v001/{i}.mp4'
 return ep+'animation/'+('batch01/' if i<9 else 'batch02/')+f'A{i:02}.mp4'
sleeve=ep+'exports/EP001-兔子弟-即梦试拍-v001.mp4'
bad=ep+'animation/sleeve01/a.mp4'
hands=ep+'exports/EP001-双手就位-v001.mp4'
b=ep+'animation/batch02/'
movie=ep+'exports/EP001-中英双语-v018.mp4'
def monitor():
 # Plate from the opening of the over-shoulder take. Match the angle of the viewer inside its editing software.
 run('-i',src(18),'-loop','1','-i',w/'plate.png','-filter_complex',"""[0:v]fps=30,scale=540:960,crop=540:302:0:255,scale=394:220,format=rgba,rotate=-0.070:ow=414:oh=254:c=none[face];[1:v]fps=30[room];[room][face]overlay=217:632,scale=2160:3840,zoompan=z='1+7*pow(1-min(on/59,1),3)':x='max(0,848-iw/zoom/2)':y='max(0,1512-ih/zoom/2)':d=1:fps=30:s=720x1280,setsar=1,format=yuv420p""",'-frames:v',105,'-c:v','libx264','-preset','veryfast','-crf',15,w/'monitor.mp4')
def grid(name,shots,cols,rows,tw,th):
 args=[];g=[]
 for i,(p,t) in enumerate(shots):
  args+=['-ss',str(t),'-i',src(p)]
  g.append(f'[{i}:v]trim=end_frame=1,scale={tw-4}:{th-4},setsar=1,pad={tw}:{th}:2:2:0x0B1729[z{i}]')
 g.append(''.join(f'[z{i}]' for i in range(len(shots)))+f'xstack=inputs={len(shots)}:layout='+'|'.join(f'{i%cols*tw}_{i//cols*th}' for i in range(len(shots)))+f',pad=720:1280:(ow-iw)/2:(oh-ih)/2:0x0B1729')
 run(*args,'-filter_complex',';'.join(g),'-frames:v',1,w/name)
if __name__=='__main__':
 if not (w/'monitor.mp4').exists(): monitor()
 if not (w/'eight.png').exists():grid('eight.png',[(i,1)for i in range(1,9)],4,2,180,320)
 if not (w/'ten.png').exists():grid('ten.png',[(i,1)for i in range(9,19)],5,2,144,256)
 if not (w/'shelf.png').exists():
  shots=[(ep+l.split('  ')[1],.85) for l in Path(ep+'work/archive01/sources.sha256').read_text().splitlines()]
  grid('shelf.png',shots+[(1368,.5)],7,6,102,182)
 q=[]
 def cut(end,p,start=0,fx='',rate=1):
  n=round(end*30)-sum(x[0] for x in q)
  assert n>0
  q.append((n,src(p),start,fx,rate))
 cut(.65,13,2.9);cut(3,6018,1.25)
 cut(4.42,movie,55.5);cut(6.15,18,.64)
 cut(9.48,w/'monitor.mp4');cut(10.25,12,1.25);cut(11.33,4,.6)
 cut(14,4331,1.66);cut(15,8180,0)
 cut(18.65,sleeve,.1)
 cut(20.03,sleeve,3.52,'crop=432:768:330:570',.19)
 cut(22,8180,1.62)
 cut(24.98,bad,2.63,'',.83);cut(27.22,8180,3.19,'eq=brightness=-0.19',.46)
 cut(29.68,hands,.12);cut(30,6,1.45)
 for i,n in enumerate([4922,9544,9360,7523,6348]):cut(30+.4*(i+1),ep+f'animation/open01/{n}.mp4',1.1)
 cut(33.75,3119,2.25);cut(36.9,3119,.86,'',.87);cut(39,3119,3.59,'',.74)
 for i in range(8):cut(39+.2*(i+1),i+1,.8)
 cut(42,w/'eight.png');cut(44,w/'monitor.mp4',1.49)
 cut(46,9,.4);cut(49,b+'desk.png');cut(51.72,6018,0)
 cut(52.6,9,2.6);cut(53.66,10,1);cut(54.7,13,1.97);cut(56.76,w/'ten.png')
 cut(60,6018,2.04,'',.65)
 cut(61.65,b+'V02.mp4',1.93);cut(64.79,4736,.45,'',1.13)
 cut(66.8,8180,2.62,'eq=brightness=-0.22',.76);cut(69,4736,3.03,'',.8)
 cut(70.78,b+'V05.mp4',2.6);cut(72.88,10,.38)
 cut(74,13,2.5);cut(77.07,w/'shelf.png');cut(78.51,sleeve,2.86);cut(79.84,hands,.9)
 cut(80.8,4,.64);cut(81.6,ep+'animation/retake08/keys.mp4',.55);cut(82.4,13,2.48);cut(85,18,2.33)
 cut(87.63,12,.55);cut(89.6,3119,.05,'fade=t=out:st=1.6:d=0.36');cut(90,3119,0,'eq=brightness=-1')
 def render(pair):
  j,(n,p,start,f,r)=pair
  output=w/f'cut{j:02}.mp4'
  if j!=33 and output.exists() and output.stat().st_size>1000:return
  v=f'setpts=(PTS-STARTPTS)/{r},fps=30,'+(f+',' if f else '')+'scale=720:1280:flags=lanczos,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=5'
  run('-ss',start,'-i',p,'-vf',v,'-an','-frames:v',n,'-c:v','libx264','-preset','veryfast','-threads',3,'-crf',16,output)
 with cf.ThreadPoolExecutor(3) as pool:list(pool.map(render,enumerate(q)))
 (w/'cuts.txt').write_text(''.join(f"file 'cut{j:02}.mp4'\n" for j in range(len(q))))
 (w/'edl.tsv').write_text(''.join(f'{j}\t{n}\t{p}\t{t}\t{fx}\t{rate}\n' for j,(n,p,t,fx,rate) in enumerate(q)))
 run('-f','concat','-safe',0,'-i',w/'cuts.txt','-c','copy',w/'base.mp4')
