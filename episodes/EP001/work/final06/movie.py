from pathlib import Path as P
import os,subprocess as sp,concurrent.futures as cf,numpy as np
os.chdir(P(__file__).resolve().parents[2])
ff='work/pilot01/ffmpeg'
w='work/final06/'
a='animation/batch02/'
b='animation/batch01/'
op='exports/EP001-开场15秒-v001.mp4'
old='exports/EP001-动态预演-v004.mp4'
seq='exports/EP001-古法编程17秒-v003.mp4'
lead='animation/open01/6348.mp4'
def av(i):return a+'A%02d.mp4'%i
Q=[]
def cut(path,start,duration,take=None):
 Q.append([path,start,duration,take or duration,[]])
def text(s,y=1464,size=61,t=0,u=30,c='white'):
 Q[-1][-1].append(f"drawtext=fontfile='/System/Library/Fonts/STHeiti Medium.ttc':text='{s}':fontsize={size}:fontcolor={c}:borderw=5:bordercolor=0x081320@0.92:x=(w-tw)/2:y={y}:enable='gte(t,{t})*lt(t,{u})'")
def box(y,h):
 Q[-1][-1].append(f'drawbox=x=60:y={y}:w=960:h={h}:color=0x0b172b@0.91:t=fill')
cut(op,0,15)
cut(av(11),.1,2);box(250,135);text('来电    客户 · 园区运营部',285,54,c='0xffda93');text('你们系统崩了！',t=.39)
cut(av(12),.18,3);text('我们一千多人，',u=1.32);text('全堵在公司门口了！',t=1.32)
cut(lead,.97,3.5,3.96);box(1060,196);text('核心系统 · 身份认证服务中断',1092,49,c='0xff9388');text('GPT · 全球服务故障',1171,49,c='0xff9388');text('研发部，集合！',u=1.62);text('谁还会手写代码？',t=1.62)
cut(b+'A03.mp4',2.33,2.2,2.71);text('我会写提示词。',t=.95)
cut(lead,4.86,.3,.24)
cut(b+'A04.mp4',.3,3);text('电话别挂。',u=.92);text('让她把工牌拿出来。',t=.92);text('四年前  ·  2026 年 12 月 17 日',205,48,1.87,c='0xffdb8e')
cut('exports/EP001-真实群聊-v004.mp4',0,12)
cut(seq,0,1)
cut(a+'F01.mp4',.06,2);text('老的工牌服务呢？',t=.24)
cut(seq,3,3.5)
cut(a+'F01.mp4',7.64,1.6);text('那就给它写回来。',t=.28)
cut('exports/EP001-双手就位-v001.mp4',.12,1.4,2.78)
cut(seq,9.50,6.7)
cut(a+'F02.mp4',4.45,.5,.84);text('他一下 Tab 都没按！')
cut(a+'F02.mp4',7.88,.3,.50)

cut(av(9),.1,2,3.25);text(')',695,311,0,.27,c='0xc3f8ff')
cut(av(10),.08,2,3.67)
cut(old,62,2)
cut('animation/perf01/刷卡前.png',0,2);text('刷一下。',t=.1,u=1.35)
cut(av(13),.03,2,3.37);text('进来了！',t=.4)
cut(av(14),.84,3);text('我原来的努力算什么',t=.22,u=2.83)
cut(av(15),0,3.1,3.15)
cut(av(14),.06,.9,.75)
cut(av(16),1.82,2,3.22);text('兔子弟。',u=1.05);text('嗯？',t=1.12,u=2)
cut(av(16),3.58,3,1.5);box(1020,257);text('access.ts',1045,41,c='0xb7d6ef');text('const user = await verifyBadge(card)',1120,43,c='0x7ce6c2');text('return user.valid && canEnter(user)',1193,43,c='0x7ce6c2');text('刚才那两行，往上翻一点。')

cut(av(17),.05,5,5.05);box(225,133);text('内部直播    3,862 人在线',258,57,c='0xffda93');text('分公司还没抄完。',t=2.62,u=4.9);Q[-1][-1].append('fade=out:st=4.8:d=0.2')
cut(old,85,3)
cut(av(18),.61,3.5,4.35)
cut(av(18),4.5,3.5,.55);box(1180,340);text('算给下一代AI',1232,79,c='0xffda93');text('上了一节课。',1362,79,t=1.48);Q[-1][-1].append('fade=out:st=3.04:d=0.09')
assert round(sum(q[2] for q in Q)*30)==2850
def render(i):
 src,ss,d,t,fx=Q[i];n=round(30*d)
 v=[f'setpts=(PTS-STARTPTS)*{d/t}','fps=30','scale=1080:1920','setsar=1','format=yuv420p','tpad=stop_mode=clone:stop_duration=1',f'trim=end_frame={n}','setpts=N/(30*TB)']+fx
 sp.run([ff,'-nostdin','-v','error','-y']+(['-loop','1'] if src.endswith('png') else [])+['-ss',str(ss),'-t',str(t),'-i',src,'-vf',','.join(v),'-an','-c:v','libx264','-threads','3','-crf','16','-preset','veryfast',w+str(i)+'.mp4'],check=True)
def sound():
 S=44100
 def audio(p):return np.frombuffer(sp.check_output([ff,'-v','error','-i',p,'-vn','-ar','44100','-ac','1','-f','f32le','-']),np.float32)
 mix=audio(w+'bed.wav').copy()
 def put(p,at,d,ss=0,r=1,g=.8,replace=True):
  x=audio(p);n=round(d*S);i=round(at*S)
  y=np.interp(ss*S+np.arange(n)*r,np.arange(len(x)),x,right=0)
  if np.max(abs(y))>0:y=y*g/np.max(abs(y))
  y[:480]*=np.linspace(0,1,480);y[-480:]*=np.linspace(1,0,480)
  if replace:mix[i:i+n]=0
  mix[i:i+n]+=y
 def voice(i,at,d,ss,r=1,g=.61):
  put(a+f'V0{i}.mp4',at,d,ss,r,g,False)
 put(op,0,15)
 voice(1,15.24,1.72,.19);voice(1,16.94,3.05,2.39,1.04)
 put(lead,20,3.5,.97,1.13,.7)
 put(b+'A03.mp4',23.5,2.5,2.33,1.23,.64)
 voice(5,26,1.04,.56);voice(5,27.04,1.90,2.47)
 voice(2,30.65,2.65,4.14,.92)
 voice(2,34.18,2.48,7.72,.9)
 voice(3,37.03,3.95,.63,.94)
 put(seq,41,17,0,1,.77); mix[round(55.5*S):round(58*S)] += audio(w+"bed.wav")[round(55.5*S):round(58*S)]*.5
 put(a+'F01.mp4',42,2,.06,1,.76)
 put(a+'F01.mp4',47.5,1.6,7.64,1,.76)
 put(a+'F02.mp4',57.2,.8,7.71,1,.15,False)
 voice(2,64.02,1.45,10.76)
 voice(1,66.15,1.68,6.4)
 voice(2,68.18,2.48,7.72,.9,.48)
 voice(4,75.00,1.03,.02)
 put(av(16),76.1,.84,4.02,1,.5,False)
 voice(4,77,2.85,1.6,.98)
 put(av(17),80,5,0,1,.67,False)
 voice(3,85.26,2.65,5.23,.96)
 mix[round(89.5*S):]=0
 put('storyboards/v006/sound/36.wav',91.59,3.2)
 P(w+'audio.raw').write_bytes(np.clip(mix,-.97,.97).astype('<f4').tobytes())
P(w+'list').write_text(''.join(f"file '{i}.mp4'\n" for i in range(len(Q))))
with cf.ThreadPoolExecutor(3) as pool:
 if not os.getenv("REMIX"): list(pool.map(render,range(len(Q))))
sound()
sp.run([ff,'-y','-v','error','-f','concat','-safe','0','-i',w+'list','-f','f32le','-ar','44100','-ac','1','-i',w+'audio.raw','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','exports/EP001-全片试剪-v006.mp4'],check=True)
