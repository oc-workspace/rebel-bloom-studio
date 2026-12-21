from pathlib import Path
import os,sys,subprocess as sp
os.chdir(Path(__file__).resolve().parents[2])
v=Path('work/v001')
w=Path('work/v004')
ff='../EP001/work/pilot01/ffmpeg'
out=Path('exports/幕后01-薅羊毛-手机框版-v004.mp4')
old='exports/幕后01-薅羊毛-审阅版-v001.mp4'
def run(*a):
 sp.run([ff,'-hide_banner','-nostdin','-loglevel','error','-y',*map(str,a)],check=True)
def tall(prefix):
 # Reflect and soften the edge colours into the 32px above and below the video.
 return (f"scale=486:864:flags=lanczos,setsar=1,format=yuv420p,split=3[{prefix}picture][{prefix}top][{prefix}tail];"
         f"[{prefix}top]crop=486:32:0:0,vflip,gblur=sigma=10:steps=2,eq=brightness=-0.075[{prefix}up];"
         f"[{prefix}tail]crop=486:32:0:832,vflip,gblur=sigma=10:steps=2,eq=brightness=-0.075[{prefix}down];"
         f"[{prefix}up][{prefix}picture][{prefix}down]vstack=inputs=3,format=rgba,pad=720:1280:117:136")
def monitor():
 # The editor displays the same framed clip in its preview panel. No full-frame EP001 on the first frame of the pull-back.
 run('-ss','1.46','-i','../EP001/animation/batch02/A18.mp4','-loop',1,'-i',v/'plate.png','-i',w/'device.png','-filter_complex',
 f"""[0:v]fps=30,{tall('m')}[face];
 [face][2:v]overlay=format=rgb,crop=540:972:90:114,scale=120:216:flags=lanczos,pad=394:222:137:3:0x0c1016,format=rgba,rotate=-0.070:ow=414:oh=254:c=none[viewer];
 [1:v]fps=30[room];[room][viewer]overlay=217:632,scale=2160:3840,zoompan=z='1+5.3*pow(1-min(on/66,1),2.4)':x='max(0,848-iw/zoom/2)':y='max(0,1512-ih/zoom/2)':d=1:fps=30:s=720x1280,setsar=1,format=yuv420p""",'-frames:v',105,'-an','-c:v','libx264','-preset','veryfast','-crf',14,w/'monitor.mp4')
if not (w/'monitor.mp4').exists():monitor()
ranges=[];edits=[];f=0;ms=[]
for row in (v/'edl.tsv').read_text().splitlines():
 j,n,p,t,fx,rate=row.split('\t'); n=int(n)
 quote=p.startswith('../EP001/') or Path(p).name in ['ten.png','shelf.png','eight.png']
 if quote:
  if ranges and f==ranges[-1][1]:ranges[-1][1]+=n
  else:ranges.append([f,f+n])
 if p.endswith('monitor.mp4'):ms.append((f,n,float(t)))
 edits.append(f"{j}\t{f}\t{f+n}\t"+('手机引用' if quote else '剪辑室内嵌手机' if p.endswith('monitor.mp4') else '幕后全屏')+'\t'+p)
 f+=n
assert f==2700 and len(ms)==2
print(ranges,'quote frames',sum(y-x for x,y in ranges),'cuts',sum('手机引用' in i for i in edits),flush=True)
(w/'引用镜头.tsv').write_text('镜号\t首帧\t结束帧（不含）\t呈现\t第一版素材\n'+'\n'.join(edits)+'\n')
s=Path('../EP001/work/bilingual14/render.py').read_text()
exec(s[s.index('def tm('):s.index('for r in (w/')])
mint='81F5CE';gold='FFD38A';red='FF9486'
def title(a,b,typ,caption,accent=gold):
 cn(a,b,'《我原来的努力算什么》    /    '+typ,59,41,mint,540,1)
 cn(a,b,caption,132,55 if len(caption)<=18 else 47,accent,540,1)
title(0,1,'主拍','10 条主拍    ·    即梦积分 100')
title(3,4.43,'正片','那句群聊里的玩笑')
title(4.43,6.2,'原片','群友    /    国宝级叛逆花')
title(9.4,11.4,'原片','GPT 挂了，全公司等他写代码开门')
title(15,18.67,'试拍 01','挽起袖口    −5 分')
title(18.67,20.1,'试拍 01','袖口穿帮    /    慢放回看')
title(22,25,'试拍 02','重拍袖口    −5 分')
title(27.2,30,'试拍 03','双手就位    −5 分')
title(30,32,'开场','五条开场镜头    25 → 0 分',red)
title(39,42,'原片','零点后的八条    8 × 5 分')
def bill(a,b,txt):
 title(a,b,'主拍',txt)
 cn(a,b,'据当次制作记录整理',1847,34,'AABDCF',540)
bill(44,46,'穿屏限免    余额 100 分')
bill(46,47.98,'来电底图    4 张 → 1 张')
bill(47.98,49,'100 − 3  =  97 分')
bill(51.7,54.7,'3 条限免    97 + 35  =  132 分')
bill(54.7,56.8,'另 7 条    132 − 33  =  99 分')
title(60,61.7,'对白原片','第一次录音    /    V02')
title(69,70.8,'对白原片','整句补录    /    V05')
title(70.8,74,'原片','10 条净少 1 分，补「拿」花了 4 分')
title(74,77.1,'原片库','41 条原片    ·    含废片')
title(77.1,79.83,'试拍','第一条也在里面')
title(79.83,82.4,'原片','正片时长    01:53')
title(82.4,84.05,'原片','即梦会员及充值    合计……')
title(84.05,85,'原片','即梦会员及充值    ¥ 0')
title(85,87.7,'原片','等兔子弟救场')
def inside(a,b,cntext,entext):
 cn(a,b,cntext,499,53,gold,540)
 en(a,b,entext,1335,44,mint,540)
inside(40.6,42,'零点后的 40 分','8 CLIPS    /    5 CREDITS EACH')
inside(54.7,56.8,'穿屏、工牌、开门  ·  限免','3 FREE    +    7 PAID')
# 41 sources, excluding the spare staging tile in the first version's contact sheet

cn(74,77.1,'两号共扣 187 分，最后余 28 分',1482,42,mint,540)
for row in (v/'dialogue.tsv').read_text().splitlines():
 a,b,t,e=row.split('|');a=float(a);b=float(b)
 if a==69:
  t=t.replace('拿',r'{\1c&H8AD3FF&}拿{\1c&HFFFFFF&}')
  e=e.replace('take',r'{\1c&H8AD3FF&}take{\1c&HCEF581&}')
 cn(a,b,t,1680,63 if len(t)<16 else 57,W,540,2)
 en(a,b,e,1760,46 if len(e)<42 else 41,mint,540,1)
(w/'quotes.ass').write_text('\n'.join(ass)+'\n')
enable='+'.join(f'between(n,{x},{y-1})' for x,y in ranges)
fonts=':fontsdir=../EP001/work/bilingual14/fonts'
graph=f"""[0:v]settb=1/30,setpts=N,split=2[clean][host];
[clean]drawbox=920/1.5:1004:107:186:0x0B1729:t=fill:enable='between(n,2220,2311)',{tall('q')}[insert];
[insert][1:v]overlay=format=rgb,format=yuv420p,ass=work/v004/quotes.ass{fonts}[quoted];
[2:v]split=2[mon1][mon2];
[mon1]trim=end_frame={ms[0][1]},settb=1/30,setpts=N+{ms[0][0]}[a];
[mon2]trim=start_frame=45:end_frame=105,settb=1/30,setpts=N+{ms[1][0]}[b];
[host][a]overlay=eof_action=pass:enable='between(n,184,283)'[h1];
[h1][b]overlay=eof_action=pass:enable='between(n,1260,1319)',ass=work/v001/titles.ass{fonts}[h2];
[h2][quoted]overlay=enable='{enable}',format=yuv420p[final]"""
(w/'edit.ffgraph').write_text(graph)
run('-reinit_filter',0,'-i',v/'base.mp4','-i',w/'device.png','-i',w/'monitor.mp4','-i',old,'-filter_complex',graph,'-map','[final]','-map','3:a:0','-c:a','copy','-c:v','libx264','-preset','veryfast','-crf',16,'-movflags','+faststart','-t',90,out)
