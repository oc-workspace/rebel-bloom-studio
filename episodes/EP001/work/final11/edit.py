from pathlib import Path
import subprocess as sp, numpy as np,os
os.chdir(Path(__file__).resolve().parents[2])
ff='work/pilot01/ffmpeg'
w='work/final11/'
def run(*args):sp.run([ff,'-nostdin','-y','-v','error',*args],check=True)
def bar(t,y,size,c='white',x='95',start=1.4,end=3):
 return f"drawtext=fontfile='/System/Library/Fonts/STHeiti Medium.ttc':text='{t}':fontsize={size}:fontcolor={c}:borderw=3:bordercolor=0x06132b@0.85:shadowy=3:shadowcolor=black@0.7:x={x}:y={y}:enable='gte(t,{start})*lt(t,{end})'"
def sub(t,start,end):
 return bar(t,1464,61,'white','(w-tw)/2',start,end).replace('borderw=3','borderw=5').replace('shadowy=3','shadowy=0').replace('0x06132b@0.85','0x081320@0.92')
def clip(i,p,ss,d,fx):
 f=['setpts=PTS-STARTPTS','fps=30','scale=1080:1920','setsar=1','format=yuv420p','tpad=stop_mode=clone:stop_duration=1',f'trim=end_frame={30*d}','setpts=N/(30*TB)']+fx
 run('-ss',str(ss),'-t',str(d),'-i',p,'-vf',','.join(f),'-an','-c:v','libx264','-preset','veryfast','-crf','16',w+str(i)+'.mp4')
def endline(s,y,col,start):
 return f"drawtext=fontfile='/System/Library/Fonts/STHeiti Medium.ttc':text='{s}':fontsize=79:fontcolor={col}:borderw=5:bordercolor=0x081320@0.92:x=(w-tw)/2:y={y}:enable='gte(t,{start})'"
endfx=['settb=1/90000','setpts=N*5000','minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=epzs:mb_size=16:vsbmc=1:scd=none','scale=1080:1920:flags=lanczos','setsar=1','format=yuv420p','tpad=stop_mode=clone:stop_duration=1','trim=end_frame=210','setpts=N/(30*TB)',"drawbox=x=60:y=1180:w=960:h=340:color=0x0b172b@0.91:t=fill:enable='gte(t,3.5)'",endline('算给下一代AI',1232,'0xffda93',3.5),endline('上了一节课。',1362,'white',4.98),'fade=out:st=6.48:d=0.28']
run('-i','animation/batch02/A18.mp4','-vf',','.join(endfx),'-an','-c:v','libx264','-preset','veryfast','-crf','15',w+'end.mp4')
clip(6,'animation/batch01/A04.mp4',.3,3,[sub('电话别挂。',0,.92),sub('让她把工牌拿出来。',.92,3)])
clip(7,'exports/EP001-真实群聊-v004.mp4',0,12,["drawbox=x=0:y=0:w=iw:h=190:color=0x07152a@0.94:t=fill:enable='lt(t,5.55)'",bar('四年前的 2026 年 12 月 17 日  在 ssh 群里',34,48,'0xffd478','(w-tw)/2',0,5.55),bar('兔子弟在群里分享用 neon 复刻的pvz',107,50,'white','(w-tw)/2',0,5.55)])
lst=Path('work/final10/list').read_text().splitlines()[:-2]
Path(w+'list').write_text('\n'.join([s.replace('final09/6.', 'final11/6.').replace('final09/7.', 'final11/7.') for s in lst]+["file 'end.mp4'"])+'\n')
out='exports/EP001-全片审阅-v011.mp4'
run('-f','concat','-safe','0','-i',w+'list','-i','exports/EP001-全片审阅-v010.mp4','-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-preset','veryfast','-crf','19','-movflags','+faststart',out)
run('-ss','27','-t','8','-i',out,'-ss','87','-t','8','-i',out,'-filter_complex','[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]','-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','16','-c:a','aac','-movflags','+faststart','exports/EP001-转场与结尾-v011.mp4')
