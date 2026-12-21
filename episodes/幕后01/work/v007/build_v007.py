from pathlib import Path
import subprocess as sp, concurrent.futures as cf, numpy as np, wave, json, os

root = Path(__file__).resolve().parents[2]
os.chdir(root)
w = Path('work/v007')
v4 = Path('work/v004')
v6 = Path('work/v006')
ep = '../EP001/'
ff = ep + 'work/pilot01/ffmpeg'
S = 44100
TOTAL_FRAMES = 4080
TAIL_FRAMES = 191
BODY_FRAMES = TOTAL_FRAMES - TAIL_FRAMES
TOTAL_SEC = TOTAL_FRAMES / 30.0

def run(*args):
    sp.run([ff, '-hide_banner', '-nostdin', '-loglevel', 'error', '-xerror', '-y', *map(str, args)], check=True)

def ffout(*args, data=None):
    return sp.check_output([ff, '-hide_banner', '-nostdin', '-v', 'error', '-xerror', '-y', *map(str, args)], input=data)

def src_ep(i):
    return ep + 'animation/' + ('batch01/' if i < 9 else 'batch02/') + f'A{i:02}.mp4'

sleeve = ep + 'exports/EP001-兔子弟-即梦试拍-v001.mp4'
bad = ep + 'animation/sleeve01/a.mp4'
hands = ep + 'exports/EP001-双手就位-v001.mp4'
b2 = ep + 'animation/batch02/'
movie = ep + 'exports/EP001-中英双语-v018.mp4'

q = []
def add_cut(end_frame, path, start=0.0, fx='', rate=1.0, mode=None):
    cur = sum(x[0] for x in q)
    n = end_frame - cur
    assert n > 0, (end_frame, cur, path)
    p = str(path)
    if mode is None:
        if p.startswith('../EP001/') or Path(p).name in ['eight.png', 'ten.png', 'shelf.png']:
            mode = '手机引用'
        elif p.endswith('monitor.mp4'):
            mode = '剪辑室内嵌手机'
        else:
            mode = '幕后全屏'
    q.append((n, p, start, fx, rate, mode))

add_cut(66,   'work/v007/yt_open.mp4', 0.0)
add_cut(216,  'animation/v002/3062.mp4', 0.0)
add_cut(342,  src_ep(13), 1.80, '', 0.80)
add_cut(528,  src_ep(14), 0.20, '', 0.75)
add_cut(581,  movie, 55.5)
add_cut(639,  src_ep(18), 0.64)
add_cut(744,  'work/v004/monitor.mp4', 0.0)
add_cut(792,  src_ep(12), 1.25)
add_cut(846,  src_ep(4), 0.60)
add_cut(960,  'animation/v002/1911.mp4', 0.0)
add_cut(1026, 'animation/v001/8180.mp4', 0.0)
add_cut(1140, sleeve, 0.10)
add_cut(1212, sleeve, 3.52, 'crop=432:768:330:570', 0.16)
add_cut(1290, 'animation/v001/8180.mp4', 1.62, '', 0.85)
add_cut(1404, bad, 2.63, '', 0.72)
add_cut(1494, 'animation/v001/8180.mp4', 3.19, 'eq=brightness=-0.19', 0.40)
add_cut(1572, hands, 0.12)
add_cut(1614, src_ep(6), 1.45)
for idx, num in enumerate([4922, 9544, 9360, 7523, 6348]):
    add_cut(1614 + 16*(idx+1), ep + f'animation/open01/{num}.mp4', 1.10)
add_cut(1794, 'animation/v001/3119.mp4', 2.25, '', 0.80)
add_cut(1869, 'animation/v001/3119.mp4', 0.86, '', 0.80)
add_cut(1935, 'animation/v001/3119.mp4', 3.59, '', 0.68)
for idx in range(8):
    add_cut(1935 + 10*(idx+1), src_ep(idx+1), 0.80)
add_cut(2085, 'work/v001/eight.png', 0.0)
add_cut(2190, 'work/v004/monitor.mp4', 1.49)
add_cut(2238, src_ep(9), 0.40)
add_cut(2328, b2 + 'desk.png', 0.0)
add_cut(2394, 'animation/v001/6018.mp4', 0.0)
add_cut(2424, src_ep(9), 2.60)
add_cut(2454, src_ep(10), 1.00)
add_cut(2484, src_ep(13), 1.97)
add_cut(2574, 'work/v001/ten.png', 0.0)
add_cut(2688, 'animation/v001/6018.mp4', 2.04, '', 0.55)
add_cut(2814, 'animation/v001/4736.mp4', 0.0, '', 0.72)
add_cut(2916, b2 + 'V02.mp4', 1.93, '', 0.90)
add_cut(2964, 'animation/v001/4736.mp4', 3.10, '', 1.00)
add_cut(3057, 'animation/v001/8180.mp4', 2.62, 'eq=brightness=-0.22', 0.65)
add_cut(3150, 'animation/v001/4736.mp4', 3.03, '', 0.65)
add_cut(3213, b2 + 'V05.mp4', 2.60)
add_cut(3288, src_ep(10), 0.38)
add_cut(3366, src_ep(13), 2.50)
add_cut(3456, 'work/v001/shelf.png', 0.0)
add_cut(3513, sleeve, 2.86)
add_cut(3570, hands, 0.90)
add_cut(3606, src_ep(4), 0.64)
add_cut(3642, ep + 'animation/retake08/keys.mp4', 0.55)
add_cut(3690, src_ep(13), 2.48)
add_cut(3804, src_ep(18), 2.33, '', 0.75)
add_cut(3889, src_ep(12), 0.55)

assert sum(x[0] for x in q) == BODY_FRAMES
shots_tsv = ['镜号\t首帧\t结束帧（不含）\t呈现\t素材']
f_cur = 0
quote_ranges = []
shelf_range = None
for idx, (n, p, st, fx, rt, mode) in enumerate(q):
    shots_tsv.append(f'{idx}\t{f_cur}\t{f_cur+n}\t{mode}\t{p}')
    if mode == '手机引用':
        if quote_ranges and quote_ranges[-1][1] == f_cur:
            quote_ranges[-1][1] += n
        else:
            quote_ranges.append([f_cur, f_cur+n])
    if p == 'work/v001/shelf.png':
        shelf_range = (f_cur, f_cur+n-1)
    f_cur += n
shots_tsv.append(f'{len(q)}\t{BODY_FRAMES}\t{TOTAL_FRAMES}\t幕后全屏\tanimation/v001/6018.mp4')
(w / '引用镜头.tsv').write_text('\n'.join(shots_tsv) + '\n')

(w / 'cuts').mkdir(exist_ok=True)
def render_cut(pair):
    j, (n, p, st, fx, rt, mode) = pair
    out = w / 'cuts' / f'cut{j:02}.mp4'
    is_img = p.endswith('.png') or p.endswith('.jpg')
    in_args = ['-loop', '1', '-i', p] if is_img else ['-ss', str(st), '-i', p]
    vf = ('fps=30,' if is_img else f'setpts=(PTS-STARTPTS)/{rt},fps=30,') + (fx + ',' if fx else '') + 'scale=720:1280:flags=lanczos,setsar=1,format=yuv420p'
    if not is_img:
        vf += ',tpad=stop_mode=clone:stop_duration=6'
    run(*in_args, '-vf', vf, '-an', '-frames:v', n, '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '2', '-crf', '15', out)

if not (w / 'base_body.mp4').exists():
    with cf.ThreadPoolExecutor(4) as pool:
        list(pool.map(render_cut, enumerate(q)))
    (w / 'cuts.txt').write_text(''.join(f"file 'cuts/cut{j:02}.mp4'\n" for j in range(len(q))))
    run('-f', 'concat', '-safe', '0', '-i', w / 'cuts.txt', '-c', 'copy', w / 'base_body.mp4')

def read_pcm(p, af=None):
    args = ['-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ar', S, '-ac', '1', '-']
    return np.frombuffer(ffout(*args), dtype='<f4').copy()

def save_wav(path, x):
    with wave.open(str(path), 'wb') as wf:
        wf.setparams((1, 2, S, len(x), 'NONE', 'none'))
        wf.writeframes((np.clip(x, -1, 1) * 32765).astype('<i2').tobytes())

def trim_speech(x):
    k = 441
    v = np.sqrt(np.mean(x[:len(x)//k*k].reshape(-1, k)**2, axis=1))
    act = np.where(v > max(0.0007, np.max(v)*0.010))[0]
    return x[max(0, k*(act[0]-4)):k*(act[-1]+7)]

def fade_edges(x, n=360):
    x = x.copy()
    x[:n] *= np.linspace(0., 1., n)
    x[-n:] *= np.linspace(1., 0., n)
    return x

def norm_speech(x, mult=1.0):
    e = x[:len(x)//441*441].reshape(-1, 441)
    loud = np.mean(e**2, axis=1)
    lvl = np.mean(loud[loud > np.max(loud)*0.016])**0.5
    return fade_edges(x * (0.147 * mult / lvl))

N = round(TOTAL_SEC * S)
narr = np.zeros(N, dtype=np.float32)
voices = np.zeros(N, dtype=np.float32)

for fn in ['j03.wav','j07.wav','o09.wav','j11.wav','n12.wav','j14.wav','j16.wav','m17.wav','j18.wav',
           'n22.wav','j23.wav','j31.wav','j32.wav','j34.wav','j35.wav','j36.wav','j37.wav','j38.wav','m39.wav','j40.wav','m41.wav','c42.wav']:
    dst = w / 'takes' / fn
    if not dst.exists():
        dst.write_bytes((v6 / 'takes' / fn).read_bytes())

def put_orig(at_sec, media_path, a_sec, b_sec, level=0.140):
    seg = read_pcm(media_path)[round(a_sec*S):round(b_sec*S)].copy()
    seg = fade_edges(seg, 400)
    rms = np.sqrt(np.mean(seg**2)) + 1e-6
    seg *= min(14.0, level / rms)
    p = round(at_sec * S)
    voices[p:p+len(seg)] += seg
    return at_sec, at_sec + len(seg)/S

orig_cues = [
    (1,  *put_orig(17.85, b2+'V03.mp4', 0.903, 2.53), 'Token 用光的时候，', 'When the tokens run out,', False),
    (2,  *put_orig(19.50, b2+'V03.mp4', 2.99, 4.34),  '你就是救世主。', 'you\x27ll save us all.', True),
    (6,  *put_orig(28.20+0.64, 'animation/v002/1911.mp4', 0.64, 1.86, 0.145), '咱的 Token 够吗？', 'Do we have enough tokens?', True),
    (8,  *put_orig(34.35, sleeve, 1.09, 2.53), '那就给它写回来。', 'Then I\x27ll code it back in.', True),
    (29, *put_orig(94.00, b2+'V02.mp4', 1.97, 3.44), '让她把工牌出来。', 'Tell her to ___ out her badge.', True),
    (30, *put_orig(95.85, b2+'V02.mp4', 2.575, 3.38), '工牌　　出来。', '___ out her badge.', True),
    (31, *put_orig(97.35, 'animation/v001/4736.mp4', 3.32, 4.34), '「拿」呢？', 'Where\x27s “take”?', True),
    (34, *put_orig(105.20, b2+'V05.mp4', 2.67, 4.42), '让她把工牌拿出来。', 'Tell her to take out her badge.', True),
]
put_orig(36.05, sleeve, 2.93, 3.90, 0.028)
save_wav(w / 'actors.wav', voices)

vo_plan = [
    (0,   2.25,  'takes/j01_b.wav',   1.02, '《努力算什么》，终于也发上 YouTube 了。', 'What Was All My Effort For? is finally on YouTube too.'),
    (101, 5.75,  'takes/j02a_b.wav',  1.00, '我用 AI 做的第一支短视频——', 'My very first AI short—'),
    (102, 8.10,  'takes/j02b1_a.wav', 1.00, '从把聊天记录截图丢给 AI 写初稿，', 'from tossing a chat screenshot to AI for a first draft,'),
    (103, 11.35, 'takes/j02b2_b.wav', 1.00, '到 B 站先上架，一共才一天半。', 'to launching on Bilibili first—took just a day and a half.'),
    (104, 15.00, 'takes/j03n_b.wav',  1.00, '回头看看这一天半经历了什么……', 'Looking back at what I went through in that day and a half…'),
    (3,   21.70, 'takes/j03.wav',     1.00, '我连短视频都没拍过，就敢拿这句话拍动画。', 'I\x27d never made a short, yet I animated that chat line.'),
    (5,   25.75, 'takes/j05n_b.wav',  1.00, '开拍前，我还问了 AI 一句。', 'Before shooting, I asked AI one question.'),
    (7,   32.10, 'takes/j07.wav',     1.00, '头一条，让他帅一下。', 'First shot. Let\x27s make him look cool.'),
    (9,   39.00, 'takes/o09.wav',     1.00, '羊毛还没薅到手，先把人家袖子薅破了。', 'I went for freebies, and ripped his sleeve instead.'),
    (11,  43.05, 'takes/j11.wav',     1.04, '重来！', 'Take two!'),
    (12,  44.30, 'takes/n12.wav',     1.00, '哎，你往哪儿撸呢？', 'Hey, which way are you rolling it?'),
    (13,  47.30, 'takes/j13n_a.wav',  1.00, '十五积分下去，我想通了。', 'Fifteen credits later, it hit me.'),
    (14,  50.00, 'takes/j14.wav',     1.00, '穿长袖……也能写代码吧？', 'You can code in long sleeves, right?'),
    (15,  53.95, 'takes/j15n_a.wav',  1.00, '开场五条拍完，没分了。', 'Five opening shots done. Zero credits left.'),
    (16,  56.70, 'takes/j16.wav',     1.00, '会员都看好了，首月三十三块。', 'I priced a membership. ¥33 for month one.'),
    (17,  60.10, 'takes/m17.wav',     1.00, '过了十二点，我一刷，', 'After midnight, I hit refresh—'),
    (18,  62.35, 'takes/j18.wav',     1.00, '诶？又有四十分了！', 'Wait—forty more credits!'),
    (19,  64.70, 'takes/j19n_b.wav',  1.00, '正好按 AI 排好的分镜，一口气拍了八条。', 'With AI\x27s shot list ready, I knocked out eight clips.'),
    (20,  69.55, 'takes/j20n_a.wav',  1.00, '不够用，我又登了自己的另一个抖音号。', 'Still short, I logged into my other Douyin account.'),
    (21,  73.15, 'takes/j21n_a.wav',  1.02, '有一百积分！', 'A hundred credits!'),
    (22,  74.75, 'takes/n22.wav',     1.00, '默认出四张图，我愣是改成一张。', 'It defaulted to four images. I switched it to one.'),
    (23,  77.80, 'takes/j23.wav',     1.00, '三分我都心疼。', 'Even three credits hurt.'),
    (24,  79.90, 'takes/j24n_b.wav',  1.00, '结果又是限免、又是做任务返分——', 'Between free trials and task rewards—'),
    (26,  83.10, 'takes/j26n_b.wav',  1.02, '十条拍完一看，居然还剩九十九分。', 'ten clips later, I somehow still had 99 credits left.'),
    (27,  87.05, 'takes/j27n_b.wav',  1.02, '我自己都想笑。', 'Even I had to laugh.'),
    (28,  89.80, 'takes/j28n_b.wav',  1.00, '前面省成这样，结果到了录对白，出状况了。', 'After saving every credit, recording dialogue hit a snag.'),
    (32,  98.90, 'takes/j31.wav',     1.00, '我自己删四个字，没事。', 'I cut four characters myself. Totally fine.'),
    (33,  102.05,'takes/j32.wav',     1.00, '他帮我省一个，我急了。', 'He skips one, and I lose it.'),
    (35,  107.40,'takes/j34.wav',     1.00, '就为这个「拿」，整句重录。', 'I redid the whole line just for “take”.'),
    (36,  110.05,'takes/j35.wav',     1.02, '四分。', 'Four credits.'),
    (37,  112.30,'takes/j36.wav',     1.00, '最后攒了四十一条原片。', 'I ended up with 41 raw clips.'),
    (38,  115.10,'takes/j37.wav',     0.96, '嗯，破袖子也算。', 'Yep. The torn sleeve counts.'),
    (39,  119.10,'takes/j38.wav',     1.00, '正片一分五十三秒。', 'Final cut: one minute, 53 seconds.'),
    (40,  121.35,'takes/m39.wav',     1.00, '即梦会员加充值，我花了……', 'Jimeng membership and top-ups? I spent…'),
    (41,  125.35,'takes/j40.wav',     1.04, '零块！', 'Zero yuan!'),
    (42,  127.05,'takes/m41.wav',     0.97, '他们在等兔子弟救场。', 'They were waiting for Bunny to save the day.'),
    (43,  129.98,'takes/c42.wav',     0.95, '我在等零点。', 'I was waiting for midnight.'),
]

vo_log = ['编号\t入点\t出点\t自然长度\t变速倍率\t录音\t旁白']
picks_map = {}
sub_cues = []

for cid, a_sec, rel_wav, g, cn_txt, en_txt in vo_plan:
    x = trim_speech(read_pcm(w / rel_wav, 'highpass=f=72'))
    raw_len = len(x) / S
    rate = 1.000
    if cid == 43:
        max_d = 1.32
        if raw_len > max_d:
            rate = raw_len / max_d
            x = trim_speech(read_pcm(w / rel_wav, f'highpass=f=72,atempo={rate:.4f}'))
    x = norm_speech(x, g)
    p = round(a_sec * S)
    b_sec = a_sec + len(x) / S
    assert not np.any(narr[p:p+len(x)]), cid
    assert not np.any(np.abs(voices[p:p+len(x)]) > 0.015), cid
    narr[p:p+len(x)] = x
    vo_log.append(f'{cid}\t{a_sec:.3f}\t{b_sec:.3f}\t{raw_len:.3f}\t{rate:.3f}\t{rel_wav}\t{cn_txt}')
    picks_map[str(cid)] = rel_wav
    sub_cues.append((a_sec, b_sec, cn_txt, en_txt, cid != 43))

for cid, a_sec, b_sec, cn_txt, en_txt, draw_sub in orig_cues:
    sub_cues.append((a_sec, b_sec, cn_txt, en_txt, draw_sub))
sub_cues.sort(key=lambda r: r[0])

(w / '旁白时间表.tsv').write_text('\n'.join(vo_log) + '\n')
(w / 'select.json').write_text(json.dumps({'picks': picks_map}, ensure_ascii=False, indent=2) + '\n')
(w / 'dialogue.tsv').write_text('\n'.join(f'{a:.2f}|{b:.2f}|{c}|{e}' for a, b, c, e, _ in sub_cues) + '\n')
save_wav(w / 'narration.wav', narr)

bed_src = Path(ep + 'work/final06/bed.py').read_text().split('for i in range(15)')[0].replace('95*S', f'{int(TOTAL_SEC)}*S').replace("ff='../pilot01/ffmpeg'", f"ff='{ff}'")
ns = {}
exec(bed_src, ns)
mix_bed = ns['mix']
note, tone, brush, impact, ding, click = ns['note'], ns['tone'], ns['brush'], ns['impact'], ns['ding'], ns['click']

for i in range(65):
    t = i * 2.0
    if (19 <= i <= 24) or (47 <= i <= 53) or (i >= 64):
        continue
    m = [50, 47, 43, 45][i % 4]
    vol = 0.019 if i < 56 else 0.026
    for j, k in enumerate([0, 7, 12, 16 if m != 47 else 15]):
        note(t + j*0.105, m + k, 1.6, vol)
    for j, k in enumerate([24, 19, 16, 19]):
        if i % 3 == 0 and j == 2:
            continue
        note(t + 0.48 + 0.37*j, m + k if k != 16 or m != 47 else m + 15, 0.23, 0.021)
    if 1 <= i < 56:
        for x_t in [t, t + 1.0]:
            tone(x_t, 84, 0.21, 0.055, 4, 0.003)
            brush(x_t + 0.5, 0.083, 0.125)

for t in [2.20, 17.60, 21.30, 32.00, 38.00, 47.00, 53.80, 62.30, 69.50, 82.80, 89.60, 109.60, 112.20, 125.35]:
    impact(t)
for t in [7.20, 21.30, 28.20, 43.00, 49.50, 53.80, 69.50, 85.80, 89.60, 98.80, 112.20, 119.00]:
    brush(t, 0.23, 0.26)
for t in [0.45, 62.32, 73.12, 82.85, 105.22, 125.38, 129.45]:
    ding(t, 880 if t != 129.45 else 690)
for idx in range(5):
    click(53.80 + idx * (16/30.0), 0.34, 0.8 + idx*0.1)
for idx in range(8):
    click(64.50 + idx * (10/30.0), 0.30, 0.8 + idx*0.09)
for t in [48.10, 52.42, 52.52, 52.68, 60.10, 61.10, 95.80, 99.60, 110.00, 128.45, 129.45]:
    click(t, 0.40)

save_wav(w / 'score.wav', mix_bed)
raw_mix = np.tanh((narr + voices * 0.92 + mix_bed) * 1.14) * 0.95
save_wav(w / 'mix.wav', raw_mix)
ffout('-i', w / 'mix.wav', '-af', 'loudnorm=I=-16:TP=-1.8:LRA=8', '-ar', '44100', '-ac', '1', '-c:a', 'pcm_s24le', w / 'master.wav')

s_helper = Path(ep + 'work/bilingual14/render.py').read_text()
helper_code = s_helper[s_helper.index('def tm('):s_helper.index('for r in (w/')]

def build_ass(is_phone):
    env = dict(globals(), W='FFFFFF')
    exec(helper_code, env)
    ass = env['ass']
    tm, box, cn, en = env['tm'], env['box'], env['cn'], env['en']
    ink = '101A2C'; mint = '81F5CE'; gold = 'FFD38A'; red = 'FF826F'

    def band(a, b, x, y, ww, h, c=ink, alpha='17', layer=0):
        box(a, b, x, y, ww, h, c)
        ass[-1] = ass[-1].replace('Dialogue: 0,', f'Dialogue: {layer},').replace(r'\an7', r'\an7\alpha&H' + alpha + '&')

    def top_card(a, b, title, text='', col=mint, y=144):
        h = 188 if text else 104
        band(a, b, 70, y, 940, h, ink, '16')
        band(a, b, 70, y, 9, h, col, '00')
        cn(a, b, title, y+52, 50 if text else 54, 'FFFFFF', 540)
        if text:
            cn(a, b, text, y+132, 68 if len(text) < 16 else 52, col, 540, 0, r'\fad(70,0)')

    def label2(a, b, title, yy=190):
        band(a, b, 72, yy-47, 936, 96, ink, '32')
        cn(a, b, title, yy, 48, gold, 540)

    def strike(a, b, x_t):
        band(a, b, 112, 855, 856, 308, ink, '0A')
        cn(a, b, 'EP001    /    剧本第九稿', 925, 46, gold, 540)
        cn(a, b, '（ 挽 起 袖 口 ）', 1050, 82, 'FFFFFF', 540)
        band(x_t, b, 293, 1045, 494, 12, red, '00', 2)

    def phone_hdr(a, b, typ, caption, accent=gold):
        cn(a, b, '《我原来的努力算什么》    /    ' + typ, 59, 41, mint, 540, 1)
        cn(a, b, caption, 132, 54 if len(caption) <= 18 else 46, accent, 540, 1)

    if not is_phone:
        label2(0.0, 2.20, '技术群小剧场   ·   幕后 01', 1310)
        top_card(2.20, 7.20, '《我原来的努力算什么》', 'YouTube 已上架', mint)
        top_card(22.20, 24.80, '技术群小剧场   /   幕后 01', '导演也是我', gold)
        label2(28.20, 32.00, '导演   /   国宝级叛逆花')
        top_card(32.00, 34.20, '第一晚   /   即梦赠送', '40 积分')
        strike(46.80, 49.50, 47.90)
        label2(56.55, 59.80, '当晚看到的会员价    首月 ¥33')
        top_card(59.80, 62.30, '当晚   /   刷新前', '23:59', gold)
        top_card(62.30, 64.50, '过了零点', '0  →  40 积分')
        top_card(69.50, 73.00, '另一个账号   /   据当次制作记录整理', '我的另一个抖音号')
        top_card(77.60, 79.80, '另一个账号   /   默认 4 张改 1 张', '100 − 3  =  97 积分')
        top_card(85.80, 89.60, '10 条视频 ＋ 1 张图   /   扣 36，领 35', '余 99 积分（净少 1 分）', gold)
        label2(89.60, 93.80, '录对白环节   /   审听原片')
        strike(98.80, 101.90, 99.55)
        top_card(101.90, 105.00, '兔子弟省下的一个字', '工牌   ＿   出来', red)
    else:
        phone_hdr(7.20, 11.40, '第一集', '从群聊截图到 B 站先上架')
        phone_hdr(11.40, 17.60, '第一集', '全程制作耗时   ·   约一天半')
        phone_hdr(17.60, 19.35, '正片', '那句群聊里的玩笑')
        phone_hdr(19.35, 21.30, '原片', '群友    /    国宝级叛逆花')
        phone_hdr(24.80, 28.20, '原片', 'GPT 挂了，全公司等他写代码开门')
        phone_hdr(34.20, 38.00, '试拍 01', '挽起袖口    −5 分')
        phone_hdr(38.00, 40.20, '试拍 01', '袖口穿帮    /    慢放回看', red)
        phone_hdr(43.00, 46.80, '试拍 02', '重拍袖口    −5 分')
        phone_hdr(49.50, 53.80, '试拍 03', '双手就位    −5 分')
        phone_hdr(53.80, 56.55, '开场', '五条开场镜头    25 → 0 分', red)
        phone_hdr(64.50, 69.50, '原片', '零点后的八条    8 × 5 分')
        phone_hdr(73.00, 74.60, '主拍', '新号初始    100 积分')
        phone_hdr(74.60, 77.60, '主拍', '来电底图    4 张 → 1 张（−3 分）')
        phone_hdr(79.80, 82.80, '主拍细账', '3 条限免 ＋ 任务返 35 分（97 + 35 = 132）')
        phone_hdr(82.80, 85.80, '主拍细账', '另 7 条扣 33 分    132 − 33 = 99 分')
        cn(73.00, 85.80, '据当次制作记录整理：10 条视频 + 1 张图，共扣 36 分、任务领 35 分', 1847, 32, 'AABDCF', 540)
        phone_hdr(93.80, 97.20, '对白原片', '第一次录音    /    V02', red)
        phone_hdr(105.00, 107.10, '对白原片', '整句补录    /    V05')
        phone_hdr(107.10, 112.20, '原片', '10 条净少 1 分，补「拿」花了 4 分')
        phone_hdr(112.20, 115.20, '原片库', '41 条原片    ·    含废片')
        cn(112.20, 115.20, '两号共扣 187 免费积分，最后余 28 分', 1482, 42, mint, 540)
        phone_hdr(115.20, 119.00, '试拍', '破袖子也在里面')
        phone_hdr(119.00, 121.40, '成片', '正片时长    01:53')
        phone_hdr(121.40, 125.30, '账单', '即梦会员加充值    合计……')
        phone_hdr(125.30, 126.80, '账单', '即梦会员及充值    ¥ 0')
        phone_hdr(126.80, 129.63, '原片', '等兔子弟救场')

    for a_sec, b_sec, cn_t, en_t, draw_sub in sub_cues:
        if not draw_sub:
            continue
        t_cn, t_en = cn_t, en_t
        if '让她把工牌拿出来' in t_cn:
            t_cn = t_cn.replace('拿', r'{\1c&H8AD3FF&}拿{\1c&HFFFFFF&}')
            t_en = t_en.replace('take', r'{\1c&H8AD3FF&}take{\1c&HCEF581&}')
        if '工牌　　出来' in t_cn:
            t_cn = '工牌  ＿  出来。'
        if not is_phone:
            band(a_sec, b_sec, 42, 1450, 996, 213, ink, '22')
            cn(a_sec, b_sec, t_cn, 1517, 60 if len(cn_t) <= 16 else 52, 'FFFFFF', 540, 2)
            en(a_sec, b_sec, t_en, 1610, 44 if len(en_t) < 42 else 38, mint, 540, 1)
        else:
            cn(a_sec, b_sec, t_cn, 1680, 60 if len(cn_t) <= 16 else 52, 'FFFFFF', 540, 2)
            en(a_sec, b_sec, t_en, 1760, 44 if len(en_t) < 42 else 38, mint, 540, 1)
    return '\n'.join(ass) + '\n', tm

titles_ass_txt, tm_fn = build_ass(False)
quotes_ass_txt, _ = build_ass(True)
(w / 'titles.ass').write_text(titles_ass_txt)
(w / 'quotes.ass').write_text(quotes_ass_txt)

srt_lines = []
for idx, (a_sec, b_sec, cn_t, en_t, _) in enumerate(sub_cues, 1):
    srt_lines.append(f'{idx}\n{tm_fn(a_sec, True)} --> {tm_fn(b_sec, True)}\n{cn_t}\n{en_t}\n')
Path('exports/幕后01-中英字幕-v007.srt').write_text('\n'.join(srt_lines))

def tall(prefix):
    return (f"scale=486:864:flags=lanczos,setsar=1,format=yuv420p,split=3[{prefix}picture][{prefix}top][{prefix}tail];"
            f"[{prefix}top]crop=486:32:0:0,vflip,gblur=sigma=10:steps=2,eq=brightness=-0.075[{prefix}up];"
            f"[{prefix}tail]crop=486:32:0:832,vflip,gblur=sigma=10:steps=2,eq=brightness=-0.075[{prefix}down];"
            f"[{prefix}up][{prefix}picture][{prefix}down]vstack=inputs=3,format=rgba,pad=720:1280:117:136")

enable_expr = '+'.join(f'between(n,{x},{y-1})' for x, y in quote_ranges)
fonts = ':fontsdir=../EP001/work/bilingual14/fonts'
sh_a, sh_b = shelf_range
graph = f"""[0:v]settb=1/30,setpts=N,split=2[clean][host];
[clean]drawbox=920/1.5:1004:107:186:0x0B1729:t=fill:enable='between(n,{sh_a},{sh_b})',{tall('q')}[insert];
[insert][1:v]overlay=format=rgb,format=yuv420p,ass=work/v007/quotes.ass{fonts}[quoted];
[2:v]split=2[mon1][mon2];
[mon1]trim=end_frame=105,settb=1/30,setpts=N+639[a];
[mon2]trim=start_frame=45:end_frame=105,tpad=stop_mode=clone:stop_duration=2,trim=end_frame=105,settb=1/30,setpts=N+2085[b];
[host][a]overlay=eof_action=pass:enable='between(n,639,743)'[h1];
[h1][b]overlay=eof_action=pass:enable='between(n,2085,2189)',ass=work/v007/titles.ass{fonts}[h2];
[h2][quoted]overlay=enable='{enable_expr}',format=yuv420p[final]"""
(w / 'edit.ffgraph').write_text(graph)

run('-reinit_filter', '0', '-i', w / 'base_body.mp4', '-i', v4 / 'device.png', '-i', v4 / 'monitor.mp4',
    '-filter_complex', graph, '-map', '[final]', '-an', '-frames:v', BODY_FRAMES,
    '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-video_track_timescale', '15360', w / 'body_framed.mp4')

(w / 'order.txt').write_text(f"file 'body_framed.mp4'\nduration {BODY_FRAMES/30:.6f}\nfile '../v005/end.mp4'\n")
full_out = Path('exports/幕后01-薅羊毛-舒展版-v007.mp4')
preview_out = Path('exports/幕后01-舒展试映-v007.mp4')

run('-f', 'concat', '-safe', '0', '-i', w / 'order.txt', '-i', w / 'master.wav',
    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '176k', '-ar', '44100',
    '-t', f'{TOTAL_SEC:.2f}', '-movflags', '+faststart', full_out)

parts = [(0, 17.8), (25.5, 32.0), (79.8, 94.0), (126.8, 136.0)]
flt = []; ports = []
for i, (pa, pb) in enumerate(parts):
    flt += [f'[0:v]trim=start={pa}:end={pb},setpts=PTS-STARTPTS[v{i}]',
            f'[0:a]atrim=start={pa}:end={pb},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={pb-pa-0.03:.4f}:d=0.028[a{i}]']
    ports.append(f'[v{i}][a{i}]')
flt.append(''.join(ports) + f'concat=n={len(parts)}:v=1:a=1[v][a]')
run('-i', full_out, '-filter_complex', ';'.join(flt), '-map', '[v]', '-map', '[a]',
    '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-r', '30', '-c:a', 'aac', '-b:a', '176k', '-movflags', '+faststart', preview_out)
