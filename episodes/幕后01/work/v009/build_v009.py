from pathlib import Path
import subprocess as sp, numpy as np, wave, json, os

root = Path(__file__).resolve().parents[2]
os.chdir(root)
w = Path('work/v009')
v4 = Path('work/v004')
v7 = Path('work/v007')
v8 = Path('work/v008')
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

def read_pcm(p, af=None):
    args = ['-i', p] + (['-af', af] if af else []) + ['-f', 'f32le', '-ar', S, '-ac', '1', '-']
    return np.frombuffer(ffout(*args), dtype='<f4').copy()

def save_wav(path, x):
    with wave.open(str(path), 'wb') as wf:
        wf.setparams((1, 2, S, len(x), 'NONE', 'none'))
        wf.writeframes((np.clip(x, -1, 1) * 32765).astype('<i2').tobytes())

def count_frames(p):
    raw = ffout('-i', p, '-map', '0:v', '-vf', 'scale=16:28', '-pix_fmt', 'gray', '-f', 'rawvideo', '-')
    return len(raw) // (16 * 28)

base_tsv_src = (v8 / '引用镜头.tsv') if (v8 / '引用镜头.tsv').exists() else (v7 / '引用镜头.tsv')
tsv_lines = base_tsv_src.read_text().strip().splitlines()
out_tsv = [tsv_lines[0]]
quote_ranges = []
shelf_range = None
for line in tsv_lines[1:]:
    num, fa, fb, mode, src = line.split('\t')
    if int(num) == 43:
        assert int(fa) == 2574 and int(fb) == 2688 and mode == '幕后全屏', line
        src = 'animation/v003/1720.mp4'
    elif int(num) in (38, 60):
        assert src == 'animation/v001/6018.mp4', line
    out_tsv.append(f'{num}\t{fa}\t{fb}\t{mode}\t{src}')
    if int(num) < 60:
        ifa, ifb = int(fa), int(fb)
        if mode == '手机引用':
            if quote_ranges and quote_ranges[-1][1] == ifa:
                quote_ranges[-1][1] = ifb
            else:
                quote_ranges.append([ifa, ifb])
        if src == 'work/v001/shelf.png':
            shelf_range = (ifa, ifb - 1)
(w / '引用镜头.tsv').write_text('\n'.join(out_tsv) + '\n')

shot43_fg = (w / 'shot43.ffgraph').read_text().strip()
shot43_mp4 = w / 'shot43_clean.mp4'
run('-i', 'animation/v003/1720.mp4', '-filter_complex', shot43_fg, '-map', '[shot43]',
    '-an', '-frames:v', 114, '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', shot43_mp4)
assert count_frames(shot43_mp4) == 114, f'shot43_clean.mp4 frame count={count_frames(shot43_mp4)}'

N = round(TOTAL_SEC * S)
narr = np.zeros(N, dtype=np.float32)
voices = read_pcm(v7 / 'actors.wav')[:N]
score = read_pcm(v7 / 'score.wav')[:N]

selected_map = {}
for row in (w / 'selected.tsv').read_text().strip().splitlines()[1:]:
    cid_s, rel_f, fs_s, vs_s, ve_s, lim_s, *_ = row.split('\t')
    selected_map[int(cid_s)] = (rel_f, float(fs_s), float(vs_s), float(ve_s), float(lim_s))

orig_cues = [
    (1,  17.85, 19.48, 'Token 用光的时候，', 'When the tokens run out,', False),
    (2,  19.50, 20.85, '你就是救世主。', 'you\'ll save us all.', True),
    (6,  28.84, 30.06, '咱的 Token 够吗？', 'Do we have enough tokens?', True),
    (8,  34.35, 35.79, '那就给它写回来。', 'Then I\'ll code it back in.', True),
    (29, 94.00, 95.47, '让她把工牌出来。', 'Tell her to ___ out her badge.', True),
    (30, 95.85, 96.65, '工牌　　出来。', '___ out her badge.', True),
    (31, 97.35, 98.37, '「拿」呢？', 'Where\'s “take”?', True),
    (34, 105.20,106.95,'让她把工牌拿出来。', 'Tell her to take out her badge.', True),
]

vo_script = [
    (0,   2.25,  5.55,  '《努力算什么》，终于也发上 YouTube 了。', 'What Was All My Effort For? is finally on YouTube too.'),
    (101, 5.65,  7.95,  '我用 AI 做的第一支短视频——', 'My very first AI short—'),
    (102, 8.15,  11.38, '从把聊天记录截图丢给 AI 写初稿，', 'from tossing a chat screenshot to AI for a first draft,'),
    (103, 11.55, 14.55, '到 B 站先上架，一共才一天半。', 'to launching on Bilibili first—took just a day and a half.'),
    (104, 14.85, 17.28, '回头看看这一天半经历了什么……', 'Looking back at what I went through in that day and a half…'),
    (3,   21.40, 25.55, '我连短视频都没拍过，就敢拿这句话拍动画。', 'I\'d never made a short, yet I animated that chat line.'),
    (5,   25.75, 28.20, '开拍前，我还问了 AI 一句。', 'Before shooting, I asked AI one question.'),
    (7,   32.10, 34.22, '头一条，让他帅一下。', 'First shot. Let\'s make him look cool.'),
    (9,   38.85, 42.85, '羊毛还没薅到手，先把人家袖子薅破了。', 'I went for freebies, and ripped his sleeve instead.'),
    (11,  43.05, 44.10, '重来！', 'Take two!'),
    (12,  44.30, 46.75, '哎，你往哪儿撸呢？', 'Hey, which way are you rolling it?'),
    (13,  47.15, 49.85, '十五积分下去，我想通了。', 'Fifteen credits later, it hit me.'),
    (14,  50.00, 52.35, '穿长袖……也能写代码吧？', 'You can code in long sleeves, right?'),
    (15,  53.90, 56.45, '开场五条拍完，没分了。', 'Five opening shots done. Zero credits left.'),
    (16,  56.45, 59.80, '会员都看好了，首月三十三块。', 'I priced a membership. ¥33 for month one.'),
    (17,  60.05, 62.22, '过了十二点，我一刷，', 'After midnight, I hit refresh—'),
    (18,  62.35, 64.45, '诶？又有四十分了！', 'Wait—forty more credits!'),
    (19,  64.55, 69.20, '正好按 AI 排好的分镜，一口气拍了八条。', 'With AI\'s shot list ready, I knocked out eight clips.'),
    (20,  69.50, 73.05, '不够用，我又登了自己的另一个抖音号。', 'Still short, I logged into my other Douyin account.'),
    (21,  73.18, 74.58, '有一百积分！', 'A hundred credits!'),
    (22,  74.70, 77.78, '默认出四张图，我愣是改成一张。', 'It defaulted to four images. I switched it to one.'),
    (23,  77.90, 79.72, '三分我都心疼。', 'Even three credits hurt.'),
    (24,  79.82, 82.78, '结果又是限免、又是做任务返分——', 'Between free trials and task rewards—'),
    (26,  83.20, 86.70, '十条拍完一看，居然还剩九十九分。', 'ten clips later, I somehow still had 99 credits left.'),
    (27,  86.76, 89.00, '我自己都想笑。', 'Even I had to laugh.'),
    (28,  89.65, 93.85, '前面省成这样，结果到了录对白，出状况了。', 'After saving every credit, recording dialogue hit a snag.'),
    (32,  98.90, 101.82,'我自己删四个字，没事。', 'I cut four characters myself. Totally fine.'),
    (33,  101.95,104.98,'他帮我省一个，我急了。', 'He skips one, and I lose it.'),
    (35,  107.30,109.92,'就为这个「拿」，整句重录。', 'I redid the whole line just for “take”.'),
    (36,  110.08,111.25,'四分。', 'Four credits.'),
    (37,  112.28,114.95,'最后攒了四十一条原片。', 'I ended up with 41 raw clips.'),
    (38,  115.18,118.65,'嗯，破袖子也算。', 'Yep. The torn sleeve counts.'),
    (39,  119.08,121.30,'正片一分五十三秒。', 'Final cut: one minute, 53 seconds.'),
    (40,  121.45,124.85,'即梦会员加充值，我花了……', 'Jimeng membership and top-ups? I spent…'),
    (41,  125.35,126.55,'零块！', 'Zero yuan!'),
    (42,  127.05,129.25,'他们在等兔子弟救场。', 'They were waiting for Bunny to save the day.'),
    (43,  130.05,131.35,'我在等零点。', 'I was waiting for midnight.'),
]

vo_log = ['编号\t入点\t出点\t自然长度\t变速倍率\t录音\t旁白']
picks_map = {}
sub_cues = []
prev_ve = 0.0

for cid, nom_vs, lim_s, cn_txt, en_txt in vo_script:
    if cid in selected_map:
        rel_wav, f_start, v_start, v_end, sel_lim = selected_map[cid]
        lim_s = sel_lim
    else:
        rel_wav = f'full/takes/g{cid}.wav'
        v_start = nom_vs
        f_start = round(v_start - 0.075, 3)
        with wave.open(str(w / rel_wav)) as wf:
            assert wf.getframerate() == 24000, rel_wav
            tot_s = wf.getnframes() / 24000.0
        v_end = round(v_start + (tot_s - 0.150), 3)

    assert v_start >= prev_ve - 1e-6, f'Non-monotonic start at {cid}: {v_start} < {prev_ve}'
    assert v_end > v_start and v_end <= lim_s + 1e-6 and v_end < 131.35, f'Limit violation at {cid}: {v_start}..{v_end} (lim {lim_s})'
    prev_ve = v_end

    seg = read_pcm(w / rel_wav)
    p = round(f_start * S)
    assert p >= 0 and p + len(seg) <= N, f'Bounds at {cid}'
    overlap = (np.abs(narr[p:p+len(seg)]) > 0.004) & (np.abs(seg) > 0.004)
    assert not np.any(overlap), f'VO active overlap at {cid}'
    actor_clash = (np.abs(voices[p:p+len(seg)]) > 0.015) & (np.abs(seg) > 0.004)
    assert not np.any(actor_clash), f'VO clashes with locked sync voice at {cid}'
    narr[p:p+len(seg)] += seg

    nat_len = v_end - v_start
    vo_log.append(f'{cid}\t{v_start:.3f}\t{v_end:.3f}\t{nat_len:.3f}\t1.000\t{rel_wav}\t{cn_txt}')
    picks_map[str(cid)] = rel_wav

    if cid == 27:
        sub_a, sub_b = 87.76, 88.90
    elif cid == 26:
        sub_a, sub_b = 83.20, 86.50
    else:
        sub_a, sub_b = v_start, v_end
    sub_cues.append((sub_a, sub_b, cn_txt, en_txt, cid != 43))

for cid, a_sec, b_sec, cn_txt, en_txt, draw_sub in orig_cues:
    sub_cues.append((a_sec, b_sec, cn_txt, en_txt, draw_sub))
sub_cues.sort(key=lambda r: r[0])

(w / '旁白时间表.tsv').write_text('\n'.join(vo_log) + '\n')
(w / 'select.json').write_text(json.dumps({'picks': picks_map}, ensure_ascii=False, indent=2) + '\n')
(w / 'dialogue.tsv').write_text('\n'.join(f'{a:.2f}|{b:.2f}|{c}|{e}' for a, b, c, e, _ in sub_cues) + '\n')
save_wav(w / 'narration.wav', narr)

all_human = narr + voices
last_human_sec = float(np.where(np.abs(all_human) > 0.008)[0].max()) / S
assert last_human_sec < 131.35, f'Human voice ended too late: {last_human_sec:.3f}s >= 131.35s'

raw_mix = np.tanh((narr + voices * 0.92 + score) * 1.14) * 0.95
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
        phone_hdr(125.30, 126.80, '账单', '即梦会员加充值    ¥ 0')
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
Path('exports/幕后01-中英字幕-v009.srt').write_text('\n'.join(srt_lines))

def tall(prefix):
    return (f"scale=486:864:flags=lanczos,setsar=1,format=yuv420p,split=3[{prefix}picture][{prefix}top][{prefix}tail];"
            f"[{prefix}top]crop=486:32:0:0,vflip,gblur=sigma=10:steps=2,eq=brightness=-0.075[{prefix}up];"
            f"[{prefix}tail]crop=486:32:0:832,vflip,gblur=sigma=10:steps=2,eq=brightness=-0.075[{prefix}down];"
            f"[{prefix}up][{prefix}picture][{prefix}down]vstack=inputs=3,format=rgba,pad=720:1280:117:136")

enable_expr = '+'.join(f'between(n,{x},{y-1})' for x, y in quote_ranges)
fonts = ':fontsdir=../EP001/work/bilingual14/fonts'
sh_a, sh_b = shelf_range
graph = f"""[0:v]settb=1/30,setpts=N[b0];
[3:v]trim=end_frame=114,settb=1/30,setpts=N+2574[s43];
[b0][s43]overlay=eof_action=pass:enable='between(n,2574,2687)',format=yuv420p,split=2[clean][host];
[clean]drawbox=920/1.5:1004:107:186:0x0B1729:t=fill:enable='between(n,{sh_a},{sh_b})',{tall('q')}[insert];
[insert][1:v]overlay=format=rgb,format=yuv420p,ass=work/v009/quotes.ass{fonts}[quoted];
[2:v]split=2[mon1][mon2];
[mon1]trim=end_frame=105,settb=1/30,setpts=N+639[a];
[mon2]trim=start_frame=45:end_frame=105,tpad=stop_mode=clone:stop_duration=2,trim=end_frame=105,settb=1/30,setpts=N+2085[b];
[host][a]overlay=eof_action=pass:enable='between(n,639,743)'[h1];
[h1][b]overlay=eof_action=pass:enable='between(n,2085,2189)',ass=work/v009/titles.ass{fonts}[h2];
[h2][quoted]overlay=enable='{enable_expr}',format=yuv420p[final]"""
(w / 'edit.ffgraph').write_text(graph)

run('-reinit_filter', '0', '-i', v7 / 'base_body.mp4', '-i', v4 / 'device.png', '-i', v4 / 'monitor.mp4', '-i', shot43_mp4,
    '-filter_complex', graph, '-map', '[final]', '-an', '-frames:v', BODY_FRAMES,
    '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-video_track_timescale', '15360', w / 'body_framed.mp4')
assert count_frames(w / 'body_framed.mp4') == BODY_FRAMES, f'body_framed frame count={count_frames(w / "body_framed.mp4")}'

(w / 'order.txt').write_text(f"file 'body_framed.mp4'\nduration {BODY_FRAMES/30:.6f}\nfile '../v005/end.mp4'\n")
full_out = Path('exports/幕后01-薅羊毛-GPT配音版-v009.mp4')
preview_out = Path('exports/幕后01-GPT试映-v009.mp4')

run('-f', 'concat', '-safe', '0', '-i', w / 'order.txt', '-i', w / 'master.wav',
    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '176k', '-ar', '44100',
    '-t', f'{TOTAL_SEC:.2f}', '-movflags', '+faststart', full_out)

parts = [(0, 17.8), (21.3, 32.0), (79.8, 94.0), (126.8, 136.0)]
flt = []; ports = []
for i, (pa, pb) in enumerate(parts):
    flt += [f'[0:v]trim=start={pa}:end={pb},setpts=PTS-STARTPTS[v{i}]',
            f'[0:a]atrim=start={pa}:end={pb},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={pb-pa-0.03:.4f}:d=0.028[a{i}]']
    ports.append(f'[v{i}][a{i}]')
flt.append(''.join(ports) + f'concat=n={len(parts)}:v=1:a=1[v][a]')
run('-i', full_out, '-filter_complex', ';'.join(flt), '-map', '[v]', '-map', '[a]',
    '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-r', '30', '-c:a', 'aac', '-b:a', '176k', '-movflags', '+faststart', preview_out)

n_frames = count_frames(full_out)
raw_a = np.frombuffer(ffout('-i', full_out, '-map', '0:a', '-ar', '44100', '-ac', '1', '-f', 'f32le', '-'), dtype=np.float32)
push_start = BODY_FRAMES / 30.0 + 1.80
rep = sp.run([ff, '-hide_banner', '-nostats', '-i', str(full_out), '-af', 'ebur128=peak=true', '-f', 'null', '-'], stderr=sp.PIPE, text=True).stderr
print(f'VERIFIED {full_out}: frames={n_frames} ({n_frames/30:.2f}s), audio={len(raw_a)/44100:.2f}s, last_human={last_human_sec:.3f}s < 131.35s (< push_start={push_start:.2f}s)')
print(rep.split('Summary:')[-1].strip(), flush=True)
assert n_frames == TOTAL_FRAMES
assert abs(n_frames/30.0 - len(raw_a)/44100) < 0.08
assert last_human_sec < 131.35 < push_start
