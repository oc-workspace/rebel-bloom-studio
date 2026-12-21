from shots import *
import numpy as np,wave
src0=Path(ep+'work/final06/bed.py').read_text().split('for i in range(15)')[0].replace('95*S','90*S').replace("ff='../pilot01/ffmpeg'","ff=ep+'work/pilot01/ffmpeg'")
exec(src0)
def store(name,x):
 with wave.open(str(w/(name+'.wav')),'wb') as f:
  f.setparams((1,2,S,N,'NONE','none'));f.writeframes((np.clip(x,-1,1)*32765).astype('<i2').tobytes())
def voice(at,x,level=.139):
 x=np.copy(x)
 x[:430]*=np.linspace(0,1,430);x[-430:]*=np.linspace(1,0,430)
 x*=min(14,level/(np.mean(x**2)**.5+.000001))
 put(at,x)
for i,l in enumerate((w/'dialogue.tsv').read_text().splitlines()):
 a,z,t,e=l.split('|');a=float(a);z=float(z)
 f=w/f't{i}.aiff'
 if (w/f'r{i}.aiff').exists():f=w/f'r{i}.aiff'
 if not f.exists():continue
 x=trim(read(str(f)))
 speed=len(x)/S/(z-a-.09)
 rate=max(.89,speed)
 if rate>1 or rate<.98:x=trim(read(str(f),f'apad=pad_dur=0.25,atempo={rate*1.025:.4f}'))
 print(i,t,round(speed,2),round(len(x)/S,2))
 voice(a+.026,x[:round((z-a-.023)*S)])
narr=mix.copy();store('guide',narr);mix*=0
def orig(t,p,a,z,level=.14):
 voice(t,read(src(p))[round(S*a):round(S*z)],level)
orig(3,b+'V03.mp4',.903,2.53);orig(4.6,b+'V03.mp4',2.99,4.34)
orig(11.97,4331,2.30,3.89);orig(15.99,sleeve,1.09,2.53)
orig(17.58,sleeve,2.93,3.94,.029)
orig(60,b+'V02.mp4',1.97,3.44)
orig(61.75,b+'V02.mp4',2.575,3.38)
orig(63.1,4736,3.32,4.34);orig(69.01,b+'V05.mp4',2.67,4.42)
dialog=mix.copy();store('actors',dialog);mix*=0
for i in range(45):
 t=i*2
 if i in [9,10,11,12,17,29,30,31,32,33,34,36,43,44]:continue
 m=[50,47,43,45][i%4]
 if i>=37:m=[43,45,47,50,43,45,50,50][i-37]
 for j,k in enumerate([0,7,12,16 if m!=47 else 15]):
  note(t+j*.105,m+k,1.6,.021 if i<36 else .032)
 for j,k in enumerate([24,19,16,19]):
  if i%3==0 and j==2:continue
  note(t+.48+.37*j,m+k if k!=16 or m!=47 else m+15,.23,.025)
 if i<36:
  for x in [t,t+1]:
   tone(x,84,.21,.066,4,.003);brush(x+.5,.083,.146)
for t in [.05,.63,2,6.01,14.94,17.89,25.9,30.03,36.92,42,49,56.86,60,72.98,74.03,84.11]:impact(t)
for t in [6.1,14,21.81,24.94,30,36.84,41.73,45.72,55.78,59.81,64.79,74,79.68]:brush(t,.23,.29)
for t in [2.01,37,45,50.12,51.78,56.08,70.03,84.14,87.72]:ding(t,880 if t!=87.72 else 690)
for i in range(5):click(30+i*.4,.35,.8+i*.1)
for i in range(8):click(39+i*.2,.32,.8+i*.09)
for t in [15,18.17,22.01,23.54,26.05,29.69,29.77,29.92,35,36,48.02,53,54.2,61.62,62.95,65.43,66.83,73.07,77.25,86.72,88.72]:click(t,.42)
for t in (26.01,65.42):brush(t,.28,.35)
for t in (35.15,36.15,86.75,87.75,88.75):tone(t,610,.083,.064,4,.001)
store('score',mix);store('mix',np.tanh((narr+dialog+mix)*1.37)*.93)
