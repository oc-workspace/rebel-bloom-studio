import os,subprocess as sp
from pathlib import Path
import numpy as np
os.chdir(Path(__file__).resolve().parents[2])
w=Path('work/v005')
ff='../EP001/work/pilot01/ffmpeg'
def probe(*a):
 return sp.check_output([ff,'-xerror','-v','error',*map(str,a)])
def frames(path):
 return [line.split(',')[-1] for line in probe('-i',path,'-map','0:v','-an','-f','framemd5','-').decode().splitlines() if not line.startswith('#')]
def audio(path):
 return np.frombuffer(probe('-i',path,'-map','0:a','-ar',44100,'-f','f32le','-'),np.float32)
old=Path('exports/幕后01-薅羊毛-手机框版-v004.mp4')
full=Path('exports/幕后01-薅羊毛-v005.mp4')
clip=Path('exports/幕后01-等零点-片尾-v005.mp4')
a,b,c,d=map(frames,(old,full,clip,w/'end.mp4'))
print('Frames: old, new, preview, replacement',len(a),len(b),len(c),len(d))
assert len(b)==2820 and a[:2629]==b[:2629] and b[2629:]==d
assert len(c)==270 and b[2550:]==c
print('Exact decoded frame match for prefix, new shot and preview.')
u,v,z=map(audio,(old,full,clip))
for x,y in [(u[:90*44100],v[:90*44100]),(v[85*44100:94*44100],z[:9*44100])]:
 corr=np.corrcoef(x,y)[0,1]
 print('Sound correlation',corr)
 assert corr>0.995
end=np.where(abs(v)>0.0113)[0].max()/44100
print('Last audible sound above -39 dB',end,'Push begins',2683/30)
assert 89<end<89.3 and abs(v[90*44100:]).max()<1e-4
