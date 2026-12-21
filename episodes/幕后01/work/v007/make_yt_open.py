from pathlib import Path
import subprocess as sp

root = Path(__file__).resolve().parents[2]
w = root / 'work/v007'
ff = str(root / '../EP001/work/pilot01/ffmpeg')
plate = root / 'work/v001/plate.png'
cover = root / '../EP001/storyboards/v006/refs/cover.png'

ass = r"""[Script Info]
ScriptType: v4.00+
PlayResX: 620
PlayResY: 380
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: UI,Heiti SC,24,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(0,0)\p1\1c&H1F1F1F&}m 0 0 l 620 0 620 380 0 380
Dialogue: 1,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(0,0)\p1\1c&H292929&}m 0 0 l 620 0 620 56 0 56
Dialogue: 2,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(22,15)\p1\1c&H2222FF&}m 0 0 l 34 0 34 24 0 24
Dialogue: 3,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(34,21)\p1\1c&HFFFFFF&}m 0 0 l 11 6 0 12
Dialogue: 2,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(68,15)\fs24\1c&HFFFFFF&\b1}YouTube Studio   ·   视频已发布
Dialogue: 1,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(22,76)\p1\1c&H141414&}m 0 0 l 576 0 576 220 0 220
Dialogue: 2,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(212,96)\fs26\1c&HFFFFFF&\b1}我原来的努力算什么
Dialogue: 2,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(212,134)\fs18\1c&HBBBBBB&\b0}What Was All My Effort For?  ·  01:53
Dialogue: 2,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(212,176)\p1\1c&H2B4C23&}m 0 0 l 226 0 226 38 0 38
Dialogue: 3,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(226,184)\fs20\1c&H7CFC9A&\b1}✓  公开  ·  Published
Dialogue: 2,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(212,236)\fs17\1c&H999999&\b0}中英双语版  ·  高清 (HD) 处理已完成
Dialogue: 2,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an7\pos(476,318)\p1\1c&HFFFFFF&}m 0 0 l 122 0 122 42 0 42
Dialogue: 3,0:00:00.00,0:00:05.00,UI,,0,0,0,,{\an5\pos(537,339)\fs20\1c&H111111&\b1}完成
"""
(w / 'yt_card.ass').write_text(ass)

fg = (
    f"color=c=0x1F1F1F:s=620x380:r=30:d=2.5,ass={w}/yt_card.ass:fontsdir={root}/../EP001/work/bilingual14/fonts[card0];"
    f"[1:v]scale=156:192:force_original_aspect_ratio=increase,crop=156:188[thumb];"
    f"[card0][thumb]overlay=34:92,format=rgba,rotate=-0.068:ow=650:oh=425:c=none[rot];"
    f"[0:v]fps=30,setsar=1[room];"
    f"[room][rot]overlay=118:595,scale=1440:2560,"
    f"zoompan=z='1.08-0.08*min(on/65,1)':x='(iw-iw/zoom)*0.32':y='(ih-ih/zoom)*0.48':d=1:fps=30:s=720x1280,setsar=1,format=yuv420p[v]"
)
sp.run([ff, '-nostdin', '-loglevel', 'error', '-y', '-loop', '1', '-i', str(plate), '-loop', '1', '-i', str(cover),
        '-filter_complex', fg, '-map', '[v]', '-frames:v', '66', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', str(w / 'yt_open.mp4')], check=True)
