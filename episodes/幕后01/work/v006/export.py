from pathlib import Path
import os,subprocess as sp,numpy as np
os.chdir(Path(__file__).resolve().parent)
ff='../../../EP001/work/pilot01/ffmpeg'
v5=Path('../../exports/幕后01-薅羊毛-v005.mp4')
v6=Path('../../exports/幕后01-薅羊毛-旁白版-v006.mp4')
preview=Path('../../exports/幕后01-旁白试映-v006.mp4')
def run(*args):
 return sp.check_output([ff,'-hide_banner','-loglevel','error','-xerror','-nostdin','-y',*map(str,args)])
assert not v6.exists() and not preview.exists()
run('-i',v5,'-i','master.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','176k','-ar',44100,'-t','94','-movflags','+faststart',v6)
# A short audition cut: opening, torn sleeve, reward, ending. Short edge fades at the cuts.
parts=[(0,3),(18.433333,23),(56,60),(85,94)]
filters=[];ports=[]
for i,(a,b) in enumerate(parts):
 filters+=[f'[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}]',f'[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:d=0.018,afade=t=out:st={b-a-.03:.4f}:d=0.028[a{i}]']
 ports.append(f'[v{i}][a{i}]')
filters+=[''.join(ports)+f'concat=n={len(parts)}:v=1:a=1[v][a]']
run('-i',v6,'-filter_complex',';'.join(filters),'-map','[v]','-map','[a]','-c:v','libx264','-preset','fast','-crf',16,'-r',30,'-c:a','aac','-b:a','176k','-movflags','+faststart',preview)
def vh(p):return run('-i',p,'-map','0:v','-c:v','copy','-f','hash','-').decode().strip()
print('v005',vh(v5),'v006',vh(v6),flush=True)
assert vh(v5)==vh(v6)
for v in [v6,preview]:
 run('-i',v,'-f','null','-')
 f=run('-i',v,'-map','0:v','-vf','scale=32:56','-pix_fmt','gray','-f','rawvideo','-')
 a=np.frombuffer(run('-i',v,'-map','0:a','-ar',44100,'-ac',1,'-f','f32le','-'),np.float32)
 frames=len(f)//(32*56)
 print(v,frames,frames/30,len(a)/44100,flush=True)
 assert abs(frames/30-len(a)/44100)<.06
 if v==v6:
  assert frames==2820
  print('Last audible sound',np.where(abs(a)>.0113)[0].max()/44100)
  assert np.max(abs(a[round(89.43*44100):]))<.001
 report=sp.run([ff,'-hide_banner','-nostats','-i',v,'-af','ebur128=peak=true','-f','null','-'],check=True,stderr=sp.PIPE).stderr.decode()
 print(report.split('Summary:')[-1],flush=True)
