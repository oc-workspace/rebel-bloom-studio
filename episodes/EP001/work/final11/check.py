import numpy as np, subprocess as sp,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[2])
f='work/pilot01/ffmpeg'
for v in ['010','011']:
 file='exports/EP001-全片审阅-v'+v+'.mp4'
 print(v,sp.check_output([f,'-v','error','-i',file,'-map','0:a','-c','copy','-f','md5','-']).decode())
 a=np.frombuffer(sp.check_output([f,'-v','error','-ss','88','-i',file,'-vf','crop=900:820:90:320,scale=240:218,format=gray','-f','rawvideo','-']),np.uint8).reshape(-1,218,240)
 d=np.mean(abs(np.diff(a.astype(float),axis=0)),axis=(1,2))
 print(len(a), '91.5 cut diff', d[104], '91.5-94.4 near-static (<0.6) out of 86',sum(d[105:191]<.6),'mean',np.mean(d[105:191]),'max',max(d[105:191]))
for i in Path('exports').glob('*-v011.mp4'):
 print(i, sp.run([f,'-hide_banner','-i',str(i),'-map','0:v','-c','copy','-f','null','-'],capture_output=True).stderr.decode().split('frame=')[-1][:60])
sp.run([f,'-v','error','-i',file,'-vf',"select='eq(n,869)+eq(n,870)+eq(n,919)+eq(n,2744)+eq(n,2745)+eq(n,2810)',scale=300:-2,tile=3x2",'-frames:v','1','-q:v','2','-y','storyboards/v011/转场与结尾.jpg'],check=True)
