from pathlib import Path
s=Path('work/bridge17/render.py').read_text().replace('work/bridge17','work/bridge18').replace('中英双语-v017','中英双语-v018').replace('完整群聊试剪-v017','群聊与日期试剪-v018')
s=s.replace('def titles():', '''# Half-size reference, source bands retained in their original order.
bands={3:[(0,372),(372,765),(952,1138),(1177,1311)],
       4:[(0,411),(411,520),(717,815),(870,1311)],
       5:[(0,335),(335,1311)]}
def layout(idx):
 h=sum(b-a for a,b in bands[idx])+88
 width=4*round(603*1694/h/4)
 return width,(1080-width)//2,1694/h
def titles():''')
s=s.replace('for a,b,cut,words in [(A,B,372','for a,b,idx,words in [(A,B,3').replace('(B,C,411,','(B,C,4,').replace('(C,D,335,','(C,D,5,')
s=s.replace('  y=180+round(cut*1.21)',"  width,left,k=layout(idx)\n  y=180+round((bands[idx][0][1]+44)*k)").replace("words,y+53,39,'115542',550","words,y,round(32*k),'115542',540")
s=s.replace("heading(D,18,'三年后  ·  2026 年 12 月','THREE YEARS LATER   /   DEC 2026',M)","heading(D,18,'2026 年 12 月','DECEMBER 2026',M)")
s=s.replace(" box(59,60.13,68",''' # Cover the date band alone, leaving both lines about neon and the chat intact.
 box(47,55,0,0,1080,194,ink)
 cn(47,55,'2026 年 12 月 17 日  在 ssh 群里',96,55,G,540)
 label(47,55,'DEC 17, 2026    /    SSH GROUP CHAT',158,40,cream)
 box(59,60.13,68''')
s=s.replace('3:[(94,775,44,24),(94,961,161,25),(94,1146,23,25)]','3:[(94,961,161,25)]').replace('4:[(94,423,223,23),(94,530,23,23),(112,827,56,30),(94,1092,173,24)]','4:[(94,423,223,23),(94,1092,173,24)]')
s=s[:s.index("  graph.append(f'[{4+j}:v]")]+'''  width,left,k=layout(idx)
  tags=[f'row{idx}x{i}' for i in range(len(bands[idx]))]
  graph.append(f'[{4+j}:v]'+','.join(filters)+f',split={len(tags)}'+''.join('['+t+']' for t in tags))
  for i,((lo,hi),tag) in enumerate(zip(bands[idx],tags)):
   pad=',pad=iw:ih+176:0:0:0xEDEDED' if i==0 else ''
   graph.append(f'[{tag}]crop=1206:{(hi-lo)*2}:0:{2*lo}{pad}[p{tag}]')
  graph.append(''.join('[p'+t+']' for t in tags)+f'vstack=inputs={len(tags)},scale={width}:1694:flags=lanczos,setsar=1,format=yuv420p,pad=1080:1920:{left}:180:0x0B1729,loop=loop={count-1}:size=1:start=0,settb=1/30,setpts=N[card{idx}]')
''' +s[s.index(' # Leave the untouched'):]
s=s.replace("  graph.append(f'[{num}:v]",'''  width,left,k=layout(idx)
  vx=left+2*round(99*k/2);vy=180+2*round((y+89)*k/2)
  vw=2*round(298*k/2);vh=2*round(167*k/2)
  graph.append(f'[{num}:v]''').replace('scale=362:202','scale={vw}:{vh}').replace('overlay=x=294:y={2*round((180+(y+88)*730/603+2)/2)}','overlay=x={vx}:y={vy}')
Path('work/bridge18/render.py').write_text(s)
