import numpy as np, subprocess as sp,wave,sys,os,json
from cues import *
os.chdir(root)
S=44100
ff='../../../EP001/work/pilot01/ffmpeg'
def ffout(*args,data=None):
 return sp.check_output([ff,'-nostdin','-v','error','-xerror','-y',*map(str,args)],input=data)
def read(p):
 return np.frombuffer(ffout('-i',p,'-f','f32le','-ar',S,'-ac',1,'-'),dtype='<f4').copy()
def effect(x,fx):
 return np.frombuffer(ffout('-ar',S,'-ac',1,'-f','f32le','-i','-','-af',fx,'-f','f32le','-ar',S,'-ac',1,'-',data=x.astype('<f4').tobytes()),dtype='<f4').copy()
def save(name,x):
 with wave.open(str(name),'wb') as p:
  p.setparams((1,2,S,len(x),'NONE','none'))
  p.writeframes((np.clip(x,-1,1)*32765).astype('<i2').tobytes())
def rms(x):return np.mean(x**2)**.5
def cut(x,a,b):return x[round(a*S):round(b*S)]
def trim(x):
 # Retain initial consonants and unvoiced endings. Discard only silence outside the utterance.
 k=441
 v=np.sqrt(np.mean(x[:len(x)//k*k].reshape(-1,k)**2,axis=1))
 active=np.where(v>max(.0006,np.max(v)*.008))[0]
 return x[max(0,k*(active[0]-4)):k*(active[-1]+7)]
def tighten(x,d):
 # Adjust long medial pauses before applying time compression.
 if len(x)<S*d:return x
 k=441
 v=np.sqrt(np.mean(x[:len(x)//k*k].reshape(-1,k)**2,axis=1))
 quiet=v<max(.0013,v.max()*.017)
 ab=np.where(np.diff(np.r_[False,quiet,False]))[0].reshape(-1,2)
 for a,b in reversed(ab):
  if b-a<16 or a<5 or b>len(v)-5:continue
  n=min(int((b-a-10)*.85),int((len(x)-S*d)/441))
  if n<=1:continue
  x=np.r_[x[:(a+4)*k],x[(a+4+n)*k:]]
 return x
def fade(x,n=340):
 x[:n]*=np.linspace(0.,1.,n)
 x[-n:]*=np.linspace(1.,0.,n)
 return x
def prepare(i,path,a,b):
 x=read(path)
 if i in cuts:x=cut(x,*cuts[i])
 x=trim(effect(x,'highpass=f=72'))
 raw=len(x)/S
 d=b-a
 x=tighten(x,d)
 rate=max(len(x)/(d*S),1.)
 if rate>1:
  pad=np.pad(x,(0,int(S*.2)))
  for trial in range(4):
   y=trim(effect(pad,f'atempo={rate:.5f}'))
   if len(y)<=round(d*S):break
   rate*=(len(y)/S+.014)/d
  x=y
 if len(x)>round(d*S)+441:raise RuntimeError((i,len(x)/S,d))
 # Measure speech-active blocks to avoid boosting quiet pauses.
 e=x[:len(x)//441*441].reshape(-1,441)
 loud=np.mean(e**2,axis=1)
 level=np.mean(loud[loud>np.max(loud)*.016])**.5
 x*=.147*gain.get(i,1.)/level
 x=fade(x)
 return x,raw,rate
settings=json.loads(Path('select.json').read_text()) if Path('select.json').exists() else {}
picks={int(k):v for k,v in settings.get('picks',{}).items()}
cuts={int(k):v for k,v in settings.get('cuts',{}).items()}
gain={0:1.05,11:1.04,37:.95,41:.97,42:.95}
gain.update({int(k):v for k,v in settings.get('gain',{}).items()})
# Keep the closing silence locked to the camera in v005.
timing={0:(.085,2.89),5:(10.105,11.9),11:(22.035,22.88),12:(23.39,24.94),14:(27.51,29.92),35:(73.15,73.95),37:(77.17,79.68),38:(79.99,82.005),39:(82.035,83.98),40:(84.11,84.91),41:(85.06,87.49),42:(88.035,89.19)}
timing.update({int(k):v for k,v in settings.get('timing',{}).items()})
N=S*94
def stem(p):
 x=read(p)
 return np.pad(x,(0,N-len(x)))
voices=stem('../v001/actors.wav')
score=stem('../v001/score.wav')
narr=np.zeros(N)
log=['编号\t入点\t出点\t自然长度\t变速倍率\t录音\t旁白']
for i in acting:
 a,b,text,direction=cue(i)
 a,b=timing.get(i,(a+.018,b-.083))
 name=picks.get(i,f'takes/b{i:02}.wav')
 if not Path(name).exists() and 'test' in sys.argv: continue
 x,raw,rate=prepare(i,name,a,b)
 p=round(a*S)
 assert not np.any(narr[p:p+len(x)]) and (i==9 or not np.any(abs(voices[p:p+len(x)])>.008)),i
 narr[p:p+len(x)]=x
 log.append(f'{i}\t{a:.3f}\t{a+len(x)/S:.3f}\t{raw:.3f}\t{rate:.3f}\t{name}\t{text}')
 print(log[-1])
Path('旁白时间表.tsv').write_text('\n'.join(log)+'\n')
save('narration.wav',narr)
mix=np.tanh((narr+voices*.92+score)*1.14)*.95
save('mix.wav',mix)
ffout('-i','mix.wav','-af','loudnorm=I=-16:TP=-1.8:LRA=8','-ar',44100,'-ac',1,'-c:a','pcm_s24le','master.wav')
