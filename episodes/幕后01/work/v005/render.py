from pathlib import Path
import subprocess as sp,os
os.chdir(Path(__file__).resolve().parents[2])
w=Path('work/v005')
ff='../EP001/work/pilot01/ffmpeg'
old=Path('exports/幕后01-薅羊毛-手机框版-v004.mp4')
src=Path('animation/v001/6018.mp4')
full=Path('exports/幕后01-薅羊毛-v005.mp4')
clip=Path('exports/幕后01-等零点-片尾-v005.mp4')
def run(*args):
 sp.run([ff,'-nostdin','-loglevel','error','-xerror','-y',*map(str,args)],check=True)
# Match the bilingual titles to their original cues. Both clear before the push.
titles=Path('work/v001/titles.ass').read_text().splitlines()
sub=[s for s in titles if not s.startswith('Dialogue: ')]
for s in titles:
 if '0:01:27.66,0:01:29.61' in s or '0:01:28.03,0:01:29.60' in s:
  s=s.replace('0:01:27.66','0:00:00.03').replace('0:01:28.03','0:00:00.39').replace('0:01:29.61','0:00:01.80').replace('0:01:29.60','0:00:01.80')
  s=s.replace('{',r'{\fad(0,220)').replace('114,1130','398,1140').replace('852','284').replace('540,1190','540,1200')
  sub.append(s)
(w/'end.ass').write_text('\n'.join(sub)+'\n')
# Use subpixel camera coordinates. The frame retains 9:16 throughout.
ease='(0.5-0.5*cos(PI*clip((on-54)/115,0,1)))'
def x(side): return f"(372+12*{ease}+({side})*(282-144*{ease}))"
def y(side): return f"(582-36*{ease}+({side})*(282-144*{ease})*16/9)"
corners=':'.join(f"x{i}='{x(1 if i%2 else -1)}':y{i}='{y(1 if i>=2 else -1)}'" for i in range(4))
# Reproject the take's two corner credits in screen coordinates, independent of camera motion.
g=f"""[0:v]split=3[perform][ai][jm];
[ai]trim=end_frame=1,scale=720:1280,crop=136:58:10:12,format=gray,lut=y='clip((val-22)*1.3,0,255)'[aa];
[jm]trim=end_frame=1,scale=720:1280,crop=124:38:580:1224,format=gray,lut=y='clip((val-103)*1.9,0,255)'[ja];
color=white:s=136x58:r=30:d=0.04[aw];color=white:s=124x38:r=30:d=0.04[jw];
[aw][aa]alphamerge[am];[jw][ja]alphamerge[jm2];
[perform]crop=756:1344:6:0,settb=1/90000,setpts='(PTS-STARTPTS)+0.65*max(PTS-STARTPTS-1.60/TB,0)',fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=191,
perspective={corners}:eval=frame:interpolation=cubic,scale=720:1280:flags=lanczos,setsar=1,unsharp=5:5:0.35:3:3:0[base];
[base][am]overlay=10:12[one];[one][jm2]overlay=580:1224,ass={w}/end.ass:fontsdir=../EP001/work/bilingual14/fonts,fade=t=out:s=177:n=12,format=yuv420p[v]"""
(w/'tail.ffgraph').write_text(g)
run('-i',src,'-filter_complex',g,'-map','[v]','-an','-c:v','libx264','-crf',14,'-preset','fast','-video_track_timescale',15360,w/'end.mp4')
run('-i',w/'end.mp4','-vf',"select='eq(n,24)+eq(n,55)+eq(n,80)+eq(n,110)+eq(n,130)+eq(n,145)+eq(n,161)+eq(n,176)',scale=242:430,tile=4x2",'-frames:v',1,'-q:v',2,w/'check.jpg')
# The incoming cut is IDR. Stream-copy every existing frame before it.
run('-i',old,'-map','0:v','-an','-c:v','copy','-frames:v',2629,w/'keep.mp4')
(w/'order.txt').write_text("file 'keep.mp4'\nduration 87.633333\nfile 'end.mp4'\n")
run('-f','concat','-safe',0,'-i',w/'order.txt','-i',old,'-map','0:v','-map','1:a','-c:v','copy','-af','apad=whole_dur=94,atrim=end=94','-c:a','aac','-b:a','176k','-movflags','+faststart',full)
run('-ss',85,'-i',full,'-map','0:v','-map','0:a','-c:v','copy','-c:a','aac','-b:a','176k','-af','atrim=end=9','-movflags','+faststart',clip)
lines=Path('work/v004/引用镜头.tsv').read_text().splitlines()[:-2]
lines[0]=lines[0].replace('第一版素材','素材')
lines.append('57\t2629\t2820\t幕后全屏\t'+str(src))
(w/'引用镜头.tsv').write_text('\n'.join(lines)+'\n')
# Top: old take. Bottom: new live expression through the move.
s='storyboards/v005/等零点前后对照.jpg'
g="""[0:v]select='eq(n,2635)+eq(n,2652)+eq(n,2670)+eq(n,2682)',scale=234:416,pad=240:422:3:3:0x0b1729,tile=4x1[old];
[1:v]select='eq(n,2652)+eq(n,2712)+eq(n,2759)+eq(n,2804)',scale=234:416,pad=240:422:3:3:0x0b1729,tile=4x1[new];
[old][new]vstack[v]"""
run('-i',old,'-i',full,'-filter_complex',g,'-map','[v]','-frames:v',1,'-q:v',2,s)
