from pathlib import Path
import sys,os,subprocess as sp,numpy as np,wave
os.chdir(Path(__file__).resolve().parents[2])
src=Path('work/bilingual14/render.py').read_text()
exec(src[src.index('def tm('):src.index('for r in (w/')])
w=Path('work/bridge18')
d=Path('source/旧作-v015/pvz')
ff='work/pilot01/ffmpeg'
old='exports/EP001-中英双语-v014.mp4'
full='exports/EP001-中英双语-v018.mp4'
review='exports/EP001-群聊与日期试剪-v018.mp4'
fonts=':fontsdir=work/bilingual14/fonts'
def run(*args):
 sp.run([ff,'-nostdin','-loglevel','error','-y',*map(str,args)],check=True)
def pcm(file,filters='anull'):
 return np.frombuffer(sp.check_output([ff,'-v','error','-i',file,'-vn','-af',filters,'-ar','44100','-ac','1','-f','f32le','-']),np.float32).astype(float)
S=44100
def sound():
 rng=np.random.default_rng(15)
 bg=np.zeros(S*18)
 def add(t,y):
  i=round(t*S);l=max(0,min(len(bg)-i,len(y))); bg[i:i+l]+=y[:l]
 def bell(t,n,g=.03,d=2.2):
  x=np.arange(round(S*d))/S;z=6.283185*440*2**((n-69)/12)*x
  y=(np.sin(z)+.28*np.sin(2.003*z)*np.exp(-4*x)+.085*np.sin(3.01*z)*np.exp(-8*x))
  y*=np.exp(-4.6*x/d)*(1-np.exp(-x*150))*np.minimum(1,(d-x)*20)
  add(t,y*g);add(t+.19,y*g*.135)
 for j,chord in enumerate([(50,57,64,66),(47,54,62,66),(43,50,59,62),(45,52,61,64),(47,54,62,66),(43,50,59,62),(40,47,55,62),(45,52,59,64),(45,52,61,64)]):
  for i,p in enumerate(chord):bell(j*2+i*.09,p,[.043,.024,.015,.013][i],3.25)
 for t,n in [(0,78),(.48,76),(1.8,74),(3.4,71),(4.48,69),(5.02,66),(6,71),(6.45,74),(7.55,76),(8,74),(9.12,69),(10.25,71),(11,66),(12,64),(13,66),(14.34,69),(15.34,74),(15.64,78),(16.2,81),(17.1,76)]:
  bell(t,n,.029,2.05)
 for t in [.035,.19,.27,.47,.76,.84,1.13,1.27,1.56,1.77,5.97,8.91,9.03,9.2,9.57,9.67,9.84,10.17,10.49,10.64,10.78,14.30]:
  for dt,freq in [(0,960),(.062,1550)]:
   x=np.arange(3900)/S;f=freq*rng.uniform(.84,1.12)
   y=np.sin(6.283*f*x)+np.sin(6.283*f*.38*x)*.7+rng.normal(size=len(x))*.64
   add(t+dt,.032*y*np.exp(-x*89)*(1-np.exp(-2500*x)))
 for t in [15.04,17.78]:
  bell(t-.06,81,.034,.54);bell(t,86,.026,.49)
 bg*=1.55
 bg=.83*np.tanh(bg/.83)
 bg[-2000:]*=np.linspace(1,0,2000);bg[:300]*=np.linspace(0,1,300)
 main=pcm(old)[:95*S];n=29*S
 main[n-230:n]*=np.linspace(1,0,230);main[n:n+180]*=np.linspace(0,1,180)
 mix=np.concatenate([main[:n],bg,main[n:]])
 assert len(mix)==113*S
 with wave.open(str(w/'mix.wav'),'wb') as o:
  o.setnchannels(1);o.setsampwidth(2);o.setframerate(S);o.writeframes((mix*32767).astype('<i2').tobytes())
def saveass(name):
 (w/(name+'.ass')).write_text('\n'.join(ass)+'\n');del ass[1:]
def heading(a,b,zh,eng,col=G):
 cn(a,b,zh,196,66,col,540,0,r'\fad(75,45)')
 en(a,b,eng,284,46,W,540,0,r'\fad(75,45)')
 box(a,b,467,345,146,5,col)
# Half-size reference, source bands retained in their original order.
bands={3:[(0,372),(372,765),(952,1138),(1177,1311)],
       4:[(0,411),(411,520),(717,815),(870,1311)],
       5:[(0,335),(335,1311)]}
def layout(idx):
 h=sum(b-a for a,b in bands[idx])+88
 width=4*round(603*1694/h/4)
 return width,(1080-width)//2,1694/h
def titles():
 A=129/30; B=244/30; C=374/30; D=453/30
 heading(0,A,'2023 年  ·  兔子弟的手写版','2023   /   BUNNY’S HAND-CODED VERSION')
 en(0,A,'HTML  +  CSS  +  JavaScript',1248,47,"96D6FF",540)
 cn(0,A,'他想一比一复刻《植物大战僵尸》',1390,62,W,540)
 en(0,A,'He wanted to recreate Plants vs. Zombies|down to the last detail.',1505,51,cream,540)
 cn(A,D,'2026 年 9 月  ·  兔子弟在群里聊起旧作',79,50,G,540)
 en(A,D,'SEP 2026    /    BUNNY LOOKS BACK IN THE SSH CHAT',139,34,W,540)
 # English goes into added blank space immediately below the original Chinese bubble.
 for a,b,idx,words in [(A,B,3,'I coded this by hand back then.|It never moved quite like the original.'),
                     (B,C,4,'I nested divs several layers deep|and animated them by hand.'),
                     (C,D,5,'That’s as far as I got.|I lost all the code.')]:
  width,left,k=layout(idx)
  y=180+round((bands[idx][0][1]+44)*k)
  en(a,b,words,y,round(32*k),'115542',540)
 heading(D,18,'2026 年 12 月','DECEMBER 2026',M)
 cn(D,18,'同一款游戏，这次他让 AI 试了试。',1360,60,W,540)
 en(D,18,'Same game. This time, he asked AI to try.',1455,49,cream,540)
 saveass('insert')
 # Cover the date band alone, leaving both lines about neon and the chat intact.
 box(47,55,0,0,1080,194,ink)
 cn(47,55,'2026 年 12 月 17 日  在 ssh 群里',96,55,G,540)
 label(47,55,'DEC 17, 2026    /    SSH GROUP CHAT',158,40,cream)
 box(59,60.13,68,156,520,148,ink);box(59,60.13,68,156,7,148,G)
 cn(59,60.13,'回到 2030 年',203,56,G,330)
 en(59,60.13,'BACK TO 2030',269,39,W,330)
 saveass('back')
def bridge():
 args=[];graph=[];labels=[]
 def shot(name,start,count,crop,size,top,speed=1):
  i=len(labels)
  p=d/f'pvz{name}.mp4' if isinstance(name,int) else Path('source')/name
  args.extend(['-ss',str(start),'-i',p])
  graph.append(f'[{i}:v]setpts=(PTS-STARTPTS)/{speed},fps=30,{crop},scale={size}:flags=lanczos:out_range=tv,setsar=1,format=yuv420p,pad=1080:1920:(ow-iw)/2:{top}:0x0B1729,tpad=stop_mode=clone:stop_duration=0.15,trim=end_frame={count},settb=1/30,setpts=N[s{i}]')
  labels.append(f'[s{i}]')
 shot(4,0,37,'crop=888:720:0:0','1000:810',382)
 shot(4,8.20,51,'crop=950:720:150:0','1000:758',410)
 shot(6,.28,41,'crop=720:720:0:340','764:764',406)
 shot('兔子弟视频2.mp4',.72,87,'crop=592:450:518:182','1000:760',420)
 # Coordinates on a 603 x 1311 reference. Mask at original resolution before scaling.
 common=[(87,178,105,30),(113,102,200,32),(452,102,68,32)]
 masks={3:[(94,961,161,25)],
        4:[(94,423,223,23),(94,1092,173,24)],
        5:[(94,766,137,27),(94,873,137,27),(113,914,179,33)]}
 for j,(idx,cut,count) in enumerate([(3,372,115),(4,411,130),(5,335,79)]):
  args+=['-i',d/f'截图{idx}.jpg']
  filters=['format=rgb24']
  for x,y,ww,hh in common+masks[idx]:
   filters.append(f'drawbox=x={2*x}:y={2*y}:w={2*ww}:h={2*hh}:color=0x89939D:t=fill')
  filters+=[f'drawbox=x=169:y=539:w=8:h={(cut-277)*2}:color=0x198565:t=fill']
  width,left,k=layout(idx)
  tags=[f'row{idx}x{i}' for i in range(len(bands[idx]))]
  graph.append(f'[{4+j}:v]'+','.join(filters)+f',split={len(tags)}'+''.join('['+t+']' for t in tags))
  for i,((lo,hi),tag) in enumerate(zip(bands[idx],tags)):
   pad=',pad=iw:ih+176:0:0:0xEDEDED' if i==0 else ''
   graph.append(f'[{tag}]crop=1206:{(hi-lo)*2}:0:{2*lo}{pad}[p{tag}]')
  graph.append(''.join('[p'+t+']' for t in tags)+f'vstack=inputs={len(tags)},scale={width}:1694:flags=lanczos,setsar=1,format=yuv420p,pad=1080:1920:{left}:180:0x0B1729,loop=loop={count-1}:size=1:start=0,settb=1/30,setpts=N[card{idx}]')
 # Leave the untouched preview visible at both ends. Play only the actual file shared in that bubble.
 for num,idx,sid,ss,offset,duration,y in [(7,3,3,0,11,95,411),(8,5,4,8.15,10,61,373)]:
  args+=['-ss',str(ss),'-i',d/f'pvz{sid}.mp4']
  width,left,k=layout(idx)
  vx=left+2*round(99*k/2);vy=180+2*round((y+89)*k/2)
  vw=2*round(298*k/2);vh=2*round(167*k/2)
  graph.append(f'[{num}:v]fps=30,trim=end_frame={duration},scale={vw}:{vh}:flags=lanczos:out_range=tv,setsar=1,format=yuv420p,settb=1/30,setpts=N+{offset}[vid{idx}]')
  graph.append(f"[card{idx}][vid{idx}]overlay=x={vx}:y={vy}:enable='between(n,{offset},{offset+duration-1})':eof_action=pass,settb=1/30,setpts=N[live{idx}]")
 graph+=['[s0][s1][s2][live3][card4][live5][s3]concat=n=7:v=1:a=0,settb=1/30,setpts=N[base]',f'[base]ass={w}/insert.ass{fonts},format=yuv420p[out]']
 run(*args,'-filter_complex',';'.join(graph),'-map','[out]','-an','-c:v','libx264','-preset','veryfast','-crf','14','-threads','6',w/'in.mp4')
def export(draft):
 start,cut,end=(24,29,44) if draft else (0,29,95)
 fx=f'[0:v]split=2[head][tail];[head]trim=end_frame={(cut-start)*30},settb=1/30,setpts=N[h];[tail]trim=start_frame={(cut-start)*30}:end_frame={(end-start)*30},settb=1/30,setpts=N[t];[1:v]settb=1/30,setpts=N[m];[h][m][t]concat=n=3:v=1:a=0,settb=1/30,setpts=N+{start*30},ass={w}/back.ass{fonts},setpts=N'+(',scale=720:1280' if draft else '')+'[out]'
 run('-ss',start,'-t',end-start,'-i',old,'-i',w/'in.mp4','-ss',start,'-t',end-start+18,'-i',w/'mix.wav','-filter_complex',fx,'-map','[out]','-map','2:a','-r',30,'-c:v','libx264','-threads','7','-preset','veryfast','-pix_fmt','yuv420p','-crf',17 if draft else 15,'-c:a','aac','-b:a','192k','-movflags','+faststart',review if draft else full)
if 'full' in sys.argv:export(False)
else:
 sound();titles();bridge();export(True)
