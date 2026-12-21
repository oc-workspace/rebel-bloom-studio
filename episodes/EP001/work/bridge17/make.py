from pathlib import Path
s=Path('work/bridge16/render.py').read_text().replace('work/bridge16','work/bridge17').replace('中英双语-v016','中英双语-v017').replace('无旁白回忆试剪-v016','完整群聊试剪-v017')
s=s[:s.index(' A=129/30')]+r''' A=129/30; B=244/30; C=374/30; D=453/30
 heading(0,A,'2023 年  ·  兔子弟的手写版','2023   /   BUNNY’S HAND-CODED VERSION')
 en(0,A,'HTML  +  CSS  +  JavaScript',1248,47,Blu,540)
 cn(0,A,'他想一比一复刻《植物大战僵尸》',1390,62,W,540)
 en(0,A,'He wanted to recreate Plants vs. Zombies|down to the last detail.',1505,51,cream,540)
 cn(A,D,'2026 年 9 月  ·  兔子弟在群里聊起旧作',79,50,G,540)
 en(A,D,'SEP 2026    /    BUNNY LOOKS BACK IN THE SSH CHAT',139,34,W,540)
 # English goes into added blank space immediately below the original Chinese bubble.
 for a,b,cut,words in [(A,B,372,'I coded this by hand back then.|It never moved quite like the original.'),
                     (B,C,411,'I nested divs several layers deep|and animated them by hand.'),
                     (C,D,335,'That’s as far as I got.|I lost all the code.')]:
  y=180+round(cut*1.21)
  en(a,b,words,y+53,39,'115542',550)
'''.replace('Blu','"96D6FF"')+s[s.index(' heading(D,18'):]
s=s[:s.index(' shot(4,0,44')]+r''' shot(4,0,37,'crop=888:720:0:0','1000:810',382)
 shot(4,8.20,51,'crop=950:720:150:0','1000:758',410)
 shot(6,.28,41,'crop=720:720:0:340','764:764',406)
 shot('兔子弟视频2.mp4',.72,87,'crop=592:450:518:182','1000:760',420)
 # Coordinates on a 603 x 1311 reference. Mask at original resolution before scaling.
 common=[(87,178,105,30),(113,102,200,32),(452,102,68,32)]
 masks={3:[(94,775,44,24),(94,961,161,25),(94,1146,23,25)],
        4:[(94,423,223,23),(94,530,23,23),(112,827,56,30),(94,1092,173,24)],
        5:[(94,766,137,27),(94,873,137,27),(113,914,179,33)]}
 for j,(idx,cut,count) in enumerate([(3,372,115),(4,411,130),(5,335,79)]):
  args+=['-i',d/f'截图{idx}.jpg']
  filters=['format=rgb24']
  for x,y,ww,hh in common+masks[idx]:
   filters.append(f'drawbox=x={2*x}:y={2*y}:w={2*ww}:h={2*hh}:color=0x89939D:t=fill')
  filters+=[f'drawbox=x=169:y=539:w=8:h={(cut-277)*2}:color=0x198565:t=fill']
  graph.append(f'[{4+j}:v]'+','.join(filters)+f',split=2[top{idx}][bot{idx}]')
  graph.append(f'[top{idx}]crop=1206:{2*cut}:0:0,pad=iw:ih+176:0:0:0xEDEDED[u{idx}]')
  graph.append(f'[bot{idx}]crop=1206:{2622-2*cut}:0:{2*cut}[b{idx}]')
  graph.append(f'[u{idx}][b{idx}]vstack,scale=730:1694:flags=lanczos,setsar=1,format=yuv420p,pad=1080:1920:174:180:0x0B1729,loop=loop={count-1}:size=1:start=0,settb=1/30,setpts=N[card{idx}]')
 # Leave the untouched preview visible at both ends. Play only the actual file shared in that bubble.
 for num,idx,sid,ss,offset,duration,y in [(7,3,3,0,11,95,411),(8,5,4,8.15,10,61,373)]:
  args+=['-ss',str(ss),'-i',d/f'pvz{sid}.mp4']
  graph.append(f'[{num}:v]fps=30,trim=end_frame={duration},scale=362:202:flags=lanczos:out_range=tv,setsar=1,format=yuv420p,settb=1/30,setpts=N+{offset}[vid{idx}]')
  graph.append(f"[card{idx}][vid{idx}]overlay=x=294:y={2*round((180+(y+88)*730/603+2)/2)}:enable='between(n,{offset},{offset+duration-1})':eof_action=pass,settb=1/30,setpts=N[live{idx}]")
 graph+=['[s0][s1][s2][live3][card4][live5][s3]concat=n=7:v=1:a=0,settb=1/30,setpts=N[base]',f'[base]ass={w}/insert.ass{fonts},format=yuv420p[out]']
'''+s[s.index(" run(*args,'-filter_complex'"):]
Path('work/bridge17/render.py').write_text(s)
