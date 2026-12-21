import numpy as np, subprocess as sp,wave
S=44100;N=int(95*S)
mix=np.zeros(N);r=np.random.default_rng(23)
def put(at,s):
 i=round(at*S);n=min(N-i,len(s));mix[i:i+n]+=s[:n]
def noise(n):return r.normal(size=n)
def time(d):return np.arange(int(S*d))/S
def tone(at,f,d,amp,dec=3,attack=.015):
 t=time(d);env=np.minimum(1,t/attack)*np.minimum(1,(d-t)/.05)*np.exp(-dec*t/d)
 put(at,amp*env*np.sin(2*np.pi*f*t))
def brush(at,d,gain):
 t=time(d);n=noise(len(t));put(at,gain*np.sin(np.pi*t/d)**1.5*.22*np.convolve(n,np.ones(11)/5,'same'))
def click(at,v,p=1):
 t=time(.11);n=noise(len(t));put(at,v*(n*.4*np.exp(-t*420)+np.sin(6.283*p*920*t)*np.exp(-t*145)*.42+np.sin(6.283*p*310*t)*np.exp(-t*82)*.42))
 tone(at+.046,1480*p,.049,.078*v,4,.001)
def impact(at):
 t=time(.6);put(at,.27*np.sin(6.283*(49*t+27*(1-np.exp(-t*15))/15))*np.exp(-8*t))
ff='../pilot01/ffmpeg'
def read(file,fx='anull'):
 return np.frombuffer(sp.check_output([ff,'-loglevel','error','-i',file,'-af',fx,'-f','f32le','-ar',str(S),'-ac','1','-']),np.float32)
def trim(x):
 ix=np.where(abs(x)>.008)[0];return x[max(0,ix[0]-500):ix[-1]+1400]
def ding(t,f=928):
 tone(t,f,.55,.106,5,.002);tone(t+.093,f*1.5,.48,.055,5,.003)
def note(t,m,d,g):
 f=440*2**((m-69)/12)
 for k,v in [(1,1),(2,.34),(3,.1)]:tone(t,f*k,d,g*v,3,.009)
for i in range(15):click(.22+r.random()*1.68,.14,r.uniform(.6,1.3))
for t in [2.03,2.8,3.52,14.37]:
 click(t,.32);tone(t+.08,620,.144,.081,1,.002);tone(t+.19,435,.19,.079,2,.003)
for i in range(15):click(4.62+.124*i,.14,.58 if i%2 else .8)
for t in (15.01,15.21):tone(t,826,.15,.115,1)
for t in [17,17.75,18.51,19.26]:tone(t,273,.33,.046,1);tone(t,297,.33,.03,2)
for t in [20,26,41.37,57.99,60,62,63.25,66.05,80.03]:impact(t)
for t in [19.7,25.65,41,57.69,59.74,63.75,66,79.76]:brush(t,.34,.23)
for t in [41.38,41.43,41.52,41.61]:click(t,.28,.6)
for t in [0,7,15,20,26,29,33,37,41]:
 chord={0:[50,57,64],7:[47,54,62],15:[45,52,60],20:[43,50,59],26:[45,52,62],29:[50,57,66],33:[47,54,62],37:[43,50,59],41:[45,52,62]}[t]
 for i,m in enumerate(chord):note(t+i*.16,m,2.8,.036)
 if t in (29,33,37):note(t+1.07,chord[-1]+12,2.5,.034)
for i in range(32):
 t=55.5+i*.25
 base=[47,43,50,45][i//8]
 note(t,base+[12,19,24,26,31,26,24,19][i%8],.45,.042)
 if i%2==0:tone(t,55,.27,.124,4,.004);note(t,base-12,.5,.064)
 if i%4==2:brush(t,.14,.15)
for t in np.arange(55.65,59.94,.105):click(t,.22,r.uniform(.66,1.5))
ding(62.12,700);tone(62.68,280,.12,.06);ding(63.23,990);click(65.86,.38);ding(66.05,830)
for i,m in enumerate([50,57,62,66,69,74,76,78]):note(66.08+.114*i,m,3.8,.055)
for t,m in [(68,59),(69,62),(71,55),(72,62),(73,66),(74,69)]:note(t,m,2.44,.04)
for j in range(66):
 t=71+r.uniform(0,3.91);click(t,.041*(t-70),r.uniform(.6,1.3))
for i in range(5):click(78.95+i*.08,.08,.65)
ding(80.04,667);ding(85.03);click(91.47,.28);ding(91.51,850)
mix=np.tanh(mix*1.1)*.96
with wave.open('bed.wav','wb') as w:w.setparams((1,2,S,N,'NONE','none'));w.writeframes((mix*32767).astype('<i2').tobytes())
