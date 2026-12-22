from pathlib import Path
import os, wave, json
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ.setdefault('HF_HOME', str(Path.home() / '.cache/huggingface'))
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
import mlx.core as mx
import numpy as np
from mlx_audio.tts.utils import load_model

w9 = Path(__file__).resolve().parent
full_dir = w9 / 'full'
(full_dir / 'candidates').mkdir(parents=True, exist_ok=True)
(full_dir / 'takes').mkdir(parents=True, exist_ok=True)

ref_wav = w9.parent / 'v008' / 'ref_1911.wav'
base_m = load_model(os.environ['RBS_VOICE_BASE_MODEL'])
cust_m = load_model(os.environ['RBS_VOICE_MODEL'])

def read_wav24(p):
    with wave.open(str(p)) as wf:
        assert wf.getframerate() == 24000, p
        return np.frombuffer(wf.readframes(wf.getnframes()), dtype='<i2').astype(np.float32) / 32768.0

def unit_emb(audio_np):
    e = np.asarray(base_m.extract_speaker_embedding(mx.array(audio_np))).reshape(-1).astype(np.float32)
    return e / (np.linalg.norm(e) + 1e-8)

ref_np = read_wav24(ref_wav)
r_vec = base_m.extract_speaker_embedding(mx.array(ref_np)).reshape(1, 1, -1).astype(mx.float32)
spk_id = cust_m.config.talker_config.spk_id['vivian']
emb_layer = cust_m.talker.get_input_embeddings()
v_vec = emb_layer(mx.array([[spk_id]])).astype(mx.float32)

approved_rels = [
    'C/takes/g0.wav', 'B/takes/g5.wav', 'B/takes/g26.wav',
    'E/takes/g27.wav', 'B/takes/g42.wav', 'B/takes/g43.wav',
]
anchor_vecs = [unit_emb(ref_np)] + [unit_emb(read_wav24(w9 / rel)) for rel in approved_rels]
anchor_emb = np.mean(np.stack(anchor_vecs, axis=0), axis=0)
anchor_emb /= np.linalg.norm(anchor_emb) + 1e-8

class BlendedEmb:
    def __init__(self, base_layer, target_id, blend_vec):
        self.base_layer = base_layer
        self.target_id = target_id
        self.blend_vec = blend_vec
    def __call__(self, ids):
        out = self.base_layer(ids)
        if ids.shape == (1, 1) and int(ids[0, 0]) == self.target_id:
            return self.blend_vec.astype(out.dtype)
        return out

INS_SUNNY  = '语速稍快，语气坚定干练，阳光有底气，有点小得意，像和朋友聊天。'
INS_TEASE  = '语速稍快，清亮干脆，好气又好笑地跟朋友吐槽，自然生动，不拖沓。'
INS_SNAP   = '清亮干脆，果断利落，有底气，像导演现场拍板，不要大喊。'
INS_DEADPAN= '语速自然，语气干脆笃定、有底气，带点冷幽默自嘲，像和朋友聊天。'
INS_CHEEKY = '语速稍快，清亮坚定、干脆利落有底气，吐字清楚，带点理直气壮的小得意，不拖音。'
INS_CRISP  = '语速稍快，清亮自然、干脆利落，有底气，像和熟人朋友分享经历。'
INS_PERK   = '清亮阳光，语速轻快，发现惊喜时自然的小得意，有底气，不要尖叫。'
INS_SLY    = '语速稍快，语气坚定干练，带点狡黠小得意，像和朋友聊天。'
INS_CALM2  = '语气干脆平静、笃定有底气，冷幽默轻轻吐出，不拖音。'
INS_HOLD   = '语速自然，清亮有底气，说到最后自然微顿留一点悬念，像和朋友聊天。'
INS_BRISK  = '语速快，清亮干脆、坚定有底气，连贯利落不拖沓，像和朋友聊天。'

cues = [
    (101, 5.65,  7.95,  1.55, 2.25, '我用 AI 做的第一支短视频——',                   '我用 AI 做的第一支短视频，',                   INS_SUNNY),
    (102, 8.15,  11.38, 2.35, 3.15, '从把聊天记录截图丢给 AI 写初稿，',               '从把聊天记录截图丢给 AI 写初稿，',               INS_SUNNY),
    (103, 11.55, 14.55, 2.15, 2.95, '到 B 站先上架，一共才一天半。',                  '到 B 站先上架，一共才一天半。',                  INS_SUNNY),
    (104, 14.85, 17.28, 1.70, 2.35, '回头看看这一天半经历了什么……',                  '回头看看这一天半经历了什么。',                  INS_CRISP),
    (3,   21.40, 25.55, 2.85, 3.95, '我连短视频都没拍过，就敢拿这句话拍动画。',       '我连短视频都没拍过，就敢拿这句话拍动画。',       INS_SUNNY),
    (7,   32.10, 34.22, 1.40, 2.05, '头一条，让他帅一下。',                           '头一条，让他帅一下。',                           INS_SLY),
    (9,   38.85, 42.85, 2.75, 3.85, '羊毛还没薅到手，先把人家袖子薅破了。',           '羊毛还没薅到手，先把人家袖子薅破了。',           INS_TEASE),
    (11,  43.05, 44.10, 0.38, 0.90, '重来！',                                         '重来！',                                         INS_SNAP),
    (12,  44.30, 46.75, 1.30, 1.85, '哎，你往哪儿撸呢？',                             '哎，你往哪儿撸呢？',                             INS_CHEEKY),
    (13,  47.15, 49.85, 1.75, 2.55, '十五积分下去，我想通了。',                       '十五积分下去，我想通了。',                       INS_DEADPAN),
    (14,  50.00, 52.35, 1.65, 2.30, '穿长袖……也能写代码吧？',                        '穿长袖，也能写代码吧？',                        INS_DEADPAN),
    (15,  53.90, 56.45, 1.65, 2.40, '开场五条拍完，没分了。',                         '开场五条拍完，没分了。',                         INS_CRISP),
    (16,  56.45, 59.80, 2.20, 3.25, '会员都看好了，首月三十三块。',                   '会员都看好了，首月三十三块。',                   INS_CHEEKY),
    (17,  60.05, 62.22, 1.30, 2.08, '过了十二点，我一刷，',                           '过了十二点，我一刷，',                           INS_CRISP),
    (18,  62.35, 64.45, 1.30, 2.06, '诶？又有四十分了！',                             '诶？又有四十分了！',                             INS_PERK),
    (19,  64.55, 69.20, 3.05, 4.35, '正好按 AI 排好的分镜，一口气拍了八条。',         '正好按 AI 排好的分镜，一口气拍了八条。',         INS_SUNNY),
    (20,  69.50, 73.05, 2.50, 3.45, '不够用，我又登了自己的另一个抖音号。',           '不够用，我又登了自己的另一个抖音号。',           INS_SLY),
    (21,  73.18, 74.58, 0.75, 1.32, '有一百积分！',                                   '有一百积分！',                                   INS_PERK),
    (22,  74.70, 77.78, 2.20, 3.00, '默认出四张图，我愣是改成一张。',                 '默认出四张图，我愣是改成一张。',                 INS_SLY),
    (23,  77.90, 79.72, 1.05, 1.72, '三分我都心疼。',                                 '三分我都心疼。',                                 INS_SLY),
    (24,  79.82, 82.78, 2.10, 2.88, '结果又是限免、又是做任务返分——',                 '结果又是限免，又是做任务返分，',                 INS_SUNNY),
    (28,  89.65, 93.85, 2.95, 4.08, '前面省成这样，结果到了录对白，出状况了。',       '前面省成这样，结果到了录对白，出状况了。',       INS_CRISP),
    (32,  98.90, 101.82,1.65, 2.35, '我自己删四个字，没事。',                         '我自己删四个字，没事。',                         INS_CHEEKY),
    (33,  101.95,104.98,1.70, 2.35, '他帮我省一个，我急了。',                         '他帮我省一个，我急了。',                         INS_CHEEKY),
    (35,  107.30,109.92,1.75, 2.56, '就为这个「拿」，整句重录。',                     '就为这个“拿”，整句重录。',                     INS_CRISP),
    (36,  110.08,111.25,0.42, 1.05, '四分。',                                         '四分。',                                         INS_CALM2),
    (37,  112.28,114.95,1.60, 2.50, '最后攒了四十一条原片。',                         '最后攒了四十一条原片。',                         INS_SUNNY),
    (38,  115.18,118.65,1.35, 2.05, '嗯，破袖子也算。',                               '嗯，破袖子也算。',                               INS_CHEEKY),
    (39,  119.08,121.30,1.25, 2.10, '正片一分五十三秒。',                             '正片一分五十三秒。',                             INS_CRISP),
    (40,  121.45,124.85,1.95, 3.15, '即梦会员加充值，我花了……',                      '即梦会员加充值，我花了，',                      INS_HOLD),
    (41,  125.35,126.55,0.40, 1.05, '零块！',                                         '零块！',                                         INS_PERK),
]

sr = 24000
PAD_SAMPLES = 1800

def measure_and_format(x, pre_frames=4, post_frames=5):
    k = 240
    if len(x) < k * 8:
        return None
    v = np.sqrt(np.mean(x[:len(x)//k*k].reshape(-1, k)**2, axis=1))
    vmax = float(v.max())
    if vmax < 0.01:
        return None
    act = np.where(v > max(0.0007, vmax * 0.010))[0]
    if not len(act):
        return None
    s0 = max(0, (int(act[0]) - pre_frames) * k)
    s1 = min(len(x), (int(act[-1]) + post_frames) * k)
    core = x[s0:s1].copy()
    fade_n = min(150, len(core) // 8)
    if fade_n > 0:
        core[:fade_n] *= np.linspace(0.0, 1.0, fade_n)
        core[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
    vc = np.sqrt(np.mean(core[:len(core)//k*k].reshape(-1, k)**2, axis=1))
    loud = vc[vc > vc.max() * 0.016]
    lvl = float(np.sqrt(np.mean(loud**2))) if len(loud) else float(np.sqrt(np.mean(core**2)))
    gain = min(0.86 / (float(np.max(np.abs(core))) + 1e-6), 0.131 / (lvl + 1e-6))
    core *= gain
    padded = np.concatenate([np.zeros(PAD_SAMPLES, dtype=np.float32), core, np.zeros(PAD_SAMPLES, dtype=np.float32)])
    act_dur = len(core) / sr
    raw_dur = len(x) / sr
    return padded, act_dur, raw_dur

primary_specs = [
    ('a', 0.95, 586, 0.58, None),
    ('b', 0.94, 888, 0.62, None),
    ('c', 0.96, 158, 0.60, None),
    ('d', 0.95, 76,  0.64, None),
]
fallback_specs = [
    ('e', 0.95, 31,  0.56, INS_BRISK),
    ('f', 0.96, 108, 0.58, INS_BRISK),
    ('g', 0.94, 204, 0.60, INS_BRISK),
    ('h', 0.95, 512, 0.55, INS_BRISK),
    ('i', 0.95, 909, 0.54, '语速非常轻快干练，不拖音，清晰有底气地说。'),
    ('j', 0.94, 333, 0.58, '语速非常轻快干练，不拖音，清晰有底气地说。'),
]

report = []
for cid, v_start, limit_s, d_min, d_max, script_txt, tts_txt, ins in cues:
    hard_max = round(limit_s - v_start - 0.04, 3)
    soft_max = min(d_max, hard_max)
    best = None
    pre_f = 7 if cid == 16 else 4
    post_f = 2 if cid == 16 else 5
    def run_specs(spec_list):
        global best
        for tag, w_val, seed, temp, override_ins in spec_list:
            cand_p = full_dir / 'candidates' / f'g{cid}_{tag}.wav'
            use_ins = override_ins or ins
            use_txt = tts_txt.replace('，', '') if (tag in ('i', 'j') and len(tts_txt) >= 14) else tts_txt
            if cand_p.exists():
                x = read_wav24(cand_p)
            else:
                blend = w_val * r_vec + (1.0 - w_val) * v_vec
                cust_m.talker.get_input_embeddings = lambda b=blend: BlendedEmb(emb_layer, spk_id, b)
                mx.random.seed(seed)
                res = list(cust_m.generate(
                    text=use_txt,
                    voice='vivian',
                    instruct=use_ins,
                    lang_code='chinese',
                    temperature=temp,
                    top_k=40,
                    top_p=0.92,
                    repetition_penalty=1.24,
                    max_tokens=135,
                    verbose=False,
                ))
                x = np.concatenate([np.asarray(r.audio).reshape(-1) for r in res]).astype(np.float32)
                with wave.open(str(cand_p), 'wb') as wf:
                    wf.setparams((1, 2, sr, len(x), 'NONE', 'none'))
                    wf.writeframes((np.clip(x, -1, 1) * 32765).astype('<i2').tobytes())
            mf = measure_and_format(x, pre_f, post_f)
            if mf is None:
                continue
            padded, act_dur, raw_dur = mf
            emb = unit_emb(x)
            sim = float(np.dot(anchor_emb, emb))
            fits_hard = (act_dur <= hard_max) and (act_dur >= d_min * 0.85)
            fits_soft = (d_min <= act_dur <= soft_max) and (raw_dur <= act_dur + 0.65)
            score = sim + (2.0 if fits_soft else (1.0 - 0.5*max(0.0, act_dur - soft_max) if fits_hard else -5.0 - abs(act_dur - hard_max)))
            if best is None or score > best[0]:
                best = (score, fits_hard, fits_soft, sim, act_dur, raw_dur, tag, w_val, seed, temp, padded)

    run_specs(primary_specs)
    if best is None or not best[2]:
        run_specs(fallback_specs)

    assert best is not None and best[1], f'Cue {cid} exceeded hard limit! best={best[:7] if best else None}, hard_max={hard_max}'
    score, fits_hard, fits_soft, sim, act_dur, raw_dur, tag, w_val, seed, temp, padded = best
    out_p = full_dir / 'takes' / f'g{cid}.wav'
    with wave.open(str(out_p), 'wb') as wf:
        wf.setparams((1, 2, sr, len(padded), 'NONE', 'none'))
        wf.writeframes((np.clip(padded, -1, 1) * 32765).astype('<i2').tobytes())
    f_start = round(v_start - 0.075, 3)
    v_end = round(v_start + act_dur, 3)
    report.append({
        'cue': cid, 'file': f'full/takes/g{cid}.wav', 'pick': tag, 'w': w_val, 'seed': seed, 'temp': temp,
        'file_start_s': f_start, 'voice_start_s': v_start, 'voice_end_s': v_end, 'limit_s': limit_s,
        'act_dur': round(act_dur, 3), 'raw_dur': round(raw_dur, 3), 'sim': round(sim, 4), 'text': script_txt,
    })

(full_dir / 'synth_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
