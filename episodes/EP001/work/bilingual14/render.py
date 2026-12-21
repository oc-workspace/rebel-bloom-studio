from pathlib import Path
import os,subprocess as sp,sys
os.chdir(Path(__file__).resolve().parents[2])
w=Path('work/bilingual14')
ff='work/pilot01/ffmpeg'
out='exports/EP001-中英双语-v014'
def tm(t,srt=False):
 n=round(t*1000);m,n=divmod(n,60000);s,n=divmod(n,1000)
 return f'00:{m:02}:{s:02},{n:03}' if srt else f'0:{m:02}:{s:02}.{n//10:02}'
ass=['''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Speak,Arial,69,&H00FFFFFF,&H00FFFFFF,&H000F0905,&H90000000,-1,0,0,0,100,100,0,0,1,4,2,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text''']
G='FFD17C';W='FFFFFF';M='79EDC2';R='FF897C';B='96D6FF'
def line(a,b,t,y=1460,size=68,col=W,x=523,edge=0,extra=''):
 fmt=r'{\pos(%d,%d)\fs%d\bord%d\shad%d\1c&H%s&%s}'%(x,y,size,edge,2 if edge else 0,col[4:]+col[2:4]+col[:2],extra)
 ass.append(f'Dialogue: 1,{tm(a)},{tm(b)},Speak,,0,0,0,,'+fmt+t.replace('|',r'\N'))
def box(a,b,x,y,ww,h,c='0B1729'):
 col=c[4:]+c[2:4]+c[:2]
 ass.append(f'Dialogue: 0,{tm(a)},{tm(b)},Speak,,0,0,0,,'+r'{\an7\pos(%d,%d)\p1\bord0\shad0\1c&H%s&}m 0 0 l %d 0 %d %d 0 %d'%(x,y,col,ww,ww,h,h))
def label(a,b,t,y,size=51,col=G):line(a,b,t,y,size,col,540)
base=Path('work/english01/base.mp4')
ink='0B1729'
cream='FFE4AC'
def cn(a,b,t,y,s=70,c=W,x=520,e=0,fx=''):
 line(a,b,t,y,s,c,x,e,r'\fnHeiti SC\b600'+fx)
def en(a,b,t,y,s=57,c=cream,x=520,e=0,fx=''):
 line(a,b,t,y,s,c,x,e,fx)
for r in (w/'dialogue.tsv').read_text().strip().splitlines():
 a,b,zh,eng=r.split('|');a=float(a);b=float(b)
 if a>=85 or a==37: continue
 if 29<=a<37: continue
 else:
  sz=56 if len(eng)>30 else 60
  cn(a,b,zh,1407,73,W,520,5)
  en(a,b,eng,1487,sz,cream,520,4)
# Bilingual in-scene signs and time cards.
box(0,2,60,151,770,192)
cn(0,2,'2030 年 周一  上午九点 · 研发中心',208,45,G,445)
en(0,2,'MONDAY  2030    /    9 AM    /    R&D',283,43,W,445)
box(2,4.5,0,192,1080,300)
label(2,4.5,'GPT     /     09:00',259,47)
cn(2,4.5,'当前模型已满载，请换个模型再试',344,58,W,540)
en(2,4.5,'Model at capacity. Try another model.',423,50,B,540)
box(6.13,7,82,1524,916,153)
cn(6.13,7,'半小时后',1568,55,W,540)
label(6.13,7,'HALF AN HOUR LATER',1630,43)
box(15,17,60,230,960,172)
cn(15,17,'来电    客户 · 园区运营部',282,54,G,540)
label(15,17,'INCOMING CALL    /    CLIENT OPERATIONS',352,42,W)
box(20,23.5,60,1010,960,276)
cn(20,23.5,'核心系统 · 身份认证服务中断',1056,50,R,540)
label(20,23.5,'ACCESS CONTROL OFFLINE',1114,42,W)
cn(20,23.5,'GPT · 全球服务故障',1184,50,R,540)
label(20,23.5,'GPT OUTAGE WORLDWIDE',1240,42,W)
cn(29,37,'四年前的 2026 年 12 月 17 日  在 ssh 群里',98,49,G,540)
label(29,37,'4 YEARS EARLIER    /    DEC 17, 2026    /    SSH GROUP CHAT',155,36,cream)
cn(29,37,'兔子弟在群里分享用 neon 复刻的pvz',241,50,W,540)
label(29,37,'Bunny remade Plants vs. Zombies with neon.',302,46,B)
cn(37,41,"国宝级叛逆花",256,72,M,540)
label(37,41,"REBEL BLOOM",337,48,M)
box(62,64,60,596,960,610)
cn(62,64,'权限校验',646,56,W,540)
label(62,64,'BADGE VERIFICATION',710,42,B)
for a,zh,eng,y,c in [(62.1,'有效工牌   允许通行','Valid badge   /   Access granted',792,M),(62.6,'失效工牌   拒绝通行','Invalid badge   /   Access denied',936,R),(63.15,'刷卡入口已上线','Badge access restored',1088,G)]:
 cn(a,64,zh,y,53,c,540)
 label(a,64,eng,y+62,48,W)
box(80,84.8,60,200,960,165)
cn(80,84.8,'内部直播    3,862 人在线',250,56,G,540)
label(80,84.8,'STAFF LIVE    /    3,862 VIEWERS',321,46,W)
box(85,88,46,596,988,540)
cn(85,88,'国宝级叛逆花',706,57,M,540)
label(85,88,'REBEL BLOOM',770,44,M)
cn(85.17,88,'所以你的努力算什么？',910,80,W,540)
label(85.17,88,'So what was all your hard work for?',1017,55,cream)
box(91.5,94.74,56,1170,968,408)
fade=r'\fad(0,210)'
cn(91.5,94.7,'算给下一代AI',1237,71,G,540,0,fade)
en(91.5,94.7,'You just taught',1314,60,cream,540,0,fade)
cn(92.97,94.7,'上了一节课。',1425,71,W,540,0,fade)
en(92.97,94.7,'the next generation of AI a lesson.',1502,56,W,540,0,fade)
(w/'bilingual.ass').write_text('\n'.join(ass)+'\n')
# Typeset directly in source strip coordinates before applying the camera move.
template=ass[0]
def inline(name,height,cues):
 header=template.replace('PlayResY: 1920',f'PlayResY: {height}').replace('PlayResX: 1080','PlayResX: '+str(1080 if name=='light' else 780))
 ass[:]=[header]
 for x,y,size,t,col in cues:
  line(0,12,t,y,size,col,x,0,r'\an6')
 (w/(name+'.ass')).write_text('\n'.join(ass)+'\n')
inline('light',2140,[
 (908,951,53,'That took me, what,|under five minutes?','195F59'),
 (908,1862,53,'What was all my|hard work for?','195F59')])
inline('dark',730,[
 (674,157,48,"When the tokens run out,|you'll save us all.",cream),
 (674,352,39,'Bunny  /  What was all|my hard work for?',B),
 (674,633,43,'And remember, a lot of people|still use Doubao, so… yeah.',cream)])
# Three strips of unmodified redacted source per shot. Extend background via a blank scanline.
g=[]
for src,n in [("light",240),("dark",120)]:
 if src=='light':
  g.append('[1:v]split=2[early][late]')
  g.append('[early]trim=end_frame=1,crop=1080:1566:0:190,format=yuv444p[l0]')
  g.append('[late]trim=start_frame=180:end_frame=181,setpts=PTS-STARTPTS,crop=1080:1566:0:190,format=yuv444p,split[l1][l2]')
  rows=[(450,894,126),(570,784,126),(1356,210,0)]
 else:
  rows=[(0,106,114),(106,96,96),(202,160,158)]
  g.append('[2:v]trim=start_frame=240:end_frame=241,setpts=PTS-STARTPTS,crop=780:384:300:768,format=yuv444p,split=3[d0][d1][d2]')
 parts=''
 for j,(y,h,pad) in enumerate(rows):
  k=src[0]+str(j)
  g.append(f'[{k}]crop=iw:{h}:0:{y}'+(f',split[{k}pic][{k}bg]' if pad else f'[{k}pic]'))
  parts+=f'[{k}pic]'
  if pad:
   g.append(f'[{k}bg]crop=iw:2:0:ih-2,scale=iw:{pad}:flags=neighbor,setsar=1[{k}pad]')
   parts+=f'[{k}pad]'
 fx="crop=1080:1404:0:'38+146*(1-cos(PI*clip((t-0.50)/1.62,0,1)))/2+562*(1-cos(PI*clip((t-4.32)/1.20,0,1)))/2',scale=1000:1300:flags=lanczos,pad=1080:1920:40:362:0x0B1729" if src=='light' else "scale=1000:936:flags=lanczos,pad=1080:1920:40:478:0x0B1729"
 g.append(parts+f'vstack=inputs={parts.count("[")},setsar=1,ass={w}/{src}.ass,loop=loop={n-1}:size=1:start=0,settb=1/30,setpts=N,'+fx+',setsar=1,format=yuv420p['+src+']')
g+=['[light][dark]concat=n=2:v=1:a=0,settb=1/30,setpts=N+870[chat]',"[0:v][chat]overlay=enable='between(n,870,1229)':eof_action=pass,ass=work/bilingual14/bilingual.ass:fontsdir=work/bilingual14/fonts[final]"]
def render(proof):
 args=[ff,'-v','error','-y','-reinit_filter','0','-i',base]
 for _ in range(2):args+=['-i','exports/EP001-真实群聊-v004.mp4']
 if proof:
  args+=['-filter_complex',';'.join(g)+";[final]select='eq(n,875)+eq(n,960)+eq(n,1060)+eq(n,1140)',scale=340:-2,tile=4x1[check]",'-map','[check]','-frames:v','1','-q:v','2',w/'proof.jpg']
 else:
  args+=['-i','exports/EP001-全片审阅-v012.mp4','-filter_complex',';'.join(g),'-map','[final]','-map','3:a','-pix_fmt','yuv420p','-c:v','libx264','-crf','18','-preset','veryfast','-c:a','copy','-movflags','+faststart',out+'.mp4']
 sp.run(args,check=True)
render('proof' in sys.argv)
