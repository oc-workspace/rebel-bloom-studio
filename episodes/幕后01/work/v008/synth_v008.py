from pathlib import Path
import os, wave, json
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ.setdefault('HF_HOME', str(Path.home() / '.cache/huggingface'))
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
import mlx.core as mx
import numpy as np
from mlx_audio.tts.utils import load_model

w8 = Path(__file__).resolve().parent
(w8 / 'candidates').mkdir(exist_ok=True)
(w8 / 'takes').mkdir(exist_ok=True)

ref_wav = w8 / 'ref_1911.wav'
model = load_model(os.environ.get('RBS_VOICE_BASE_MODEL') or os.environ['RBS_VOICE_MODEL'])

with wave.open(str(ref_wav)) as wf:
    ref_np = np.frombuffer(wf.readframes(wf.getnframes()), dtype='<i2').astype(np.float32) / 32768.0
ref_emb = np.asarray(model.extract_speaker_embedding(mx.array(ref_np))).reshape(-1)
ref_emb /= np.linalg.norm(ref_emb) + 1e-8

cues = [
    (0,   '努力算什么，终于也发上 YouTube 了。',         2.0, 4.6),
    (101, '我用 AI 做的第一支短视频，',                  1.3, 3.3),
    (102, '从把聊天记录截图丢给 AI 写初稿，',            1.8, 4.4),
    (103, '到 B 站先上架，一共才一天半。',               1.8, 4.4),
    (104, '回头看看这一天半经历了什么。',                1.5, 3.8),
    (3,   '我连短视频都没拍过，就敢拿这句话拍动画。',    2.4, 5.2),
    (5,   '开拍前，我还问了 AI 一句。',                  1.5, 3.6),
    (7,   '头一条，让他帅一下。',                        1.3, 3.2),
    (9,   '羊毛还没薅到手，先把人家袖子薅破了。',        2.3, 5.0),
    (11,  '重来！',                                      0.35, 1.3),
    (12,  '哎，你往哪儿撸呢？',                          1.2, 3.0),
    (13,  '十五积分下去，我想通了。',                    1.5, 3.6),
    (14,  '穿长袖，也能写代码吧？',                      1.5, 3.6),
    (15,  '开场五条拍完，没分了。',                      1.5, 3.5),
    (16,  '会员都看好了，首月三十三块。',                1.8, 4.2),
    (17,  '过了十二点，我一刷，',                        1.1, 2.8),
    (18,  '诶？又有四十分了！',                          1.2, 3.0),
    (19,  '正好按 AI 排好的分镜，一口气拍了八条。',      2.3, 5.2),
    (20,  '不够用，我又登了自己的另一个抖音号。',        2.0, 4.5),
    (21,  '有一百积分！',                                0.6, 2.0),
    (22,  '默认出四张图，我愣是改成一张。',              1.8, 4.2),
    (23,  '三分我都心疼。',                              1.0, 2.6),
    (24,  '结果又是限免，又是做任务返分，',              1.8, 4.2),
    (26,  '十条拍完一看，居然还剩九十九分。',            2.2, 4.8),
    (27,  '我自己都想笑。',                              0.9, 2.5),
    (28,  '前面省成这样，结果到了录对白，出状况了。',    2.5, 5.4),
    (32,  '我自己删四个字，没事。',                      1.6, 3.8),
    (33,  '他帮我省一个，我急了。',                      1.6, 3.8),
    (35,  '就为这个“拿”，整句重录。',                    1.5, 3.6),
    (36,  '四分。',                                      0.4, 1.5),
    (37,  '最后攒了四十一条原片。',                      1.5, 3.6),
    (38,  '嗯，破袖子也算。',                            1.2, 3.6),
    (39,  '正片一分五十三秒。',                          1.2, 3.0),
    (40,  '即梦会员加充值，我花了，',                    1.6, 4.0),
    (41,  '零块！',                                      0.35, 1.4),
    (42,  '他们在等兔子弟救场。',                        1.3, 3.2),
    (43,  '我在等零点。',                                0.8, 2.2),
]

sr = 24000
report = []
for cid, text, d_min, d_max in cues:
    best = None
    for tag, seed in [('a', 586), ('b', 51), ('c', 108)]:
        cand_p = w8 / 'candidates' / f'h{cid}_{tag}.wav'
        if cand_p.exists():
            with wave.open(str(cand_p)) as wf:
                x = np.frombuffer(wf.readframes(wf.getnframes()), dtype='<i2').astype(np.float32) / 32768.0
        else:
            mx.random.seed(seed)
            res = list(model.generate(
                text=text,
                ref_audio=str(ref_wav),
                ref_text='咱的 Token 够吗？',
                lang_code='chinese',
                temperature=0.58,
                top_k=40,
                top_p=0.92,
                repetition_penalty=1.35,
                max_tokens=130,
                verbose=False,
            ))
            x = np.concatenate([np.asarray(r.audio).reshape(-1) for r in res])
            with wave.open(str(cand_p), 'wb') as wf:
                wf.setparams((1, 2, sr, len(x), 'NONE', 'none'))
                wf.writeframes((np.clip(x, -1, 1) * 32765).astype('<i2').tobytes())

        k = sr // 100
        if len(x) < k * 10:
            continue
        v = np.sqrt(np.mean(x[:len(x)//k*k].reshape(-1, k)**2, axis=1))
        act = np.where(v > max(0.002, v.max() * 0.02))[0]
        if not len(act):
            continue
        act_dur = (act[-1] - act[0] + 1) * 0.01
        raw_dur = len(x) / sr
        emb = np.asarray(model.extract_speaker_embedding(mx.array(x))).reshape(-1)
        emb /= np.linalg.norm(emb) + 1e-8
        sim = float(np.dot(ref_emb, emb))
        in_range = (d_min <= act_dur <= d_max) and (raw_dur <= d_max + 0.8)
        score = sim + (1.0 if in_range else -abs(act_dur - 0.5*(d_min+d_max)))
        if best is None or score > best[0]:
            best = (score, sim, act_dur, raw_dur, tag, cand_p)

    assert best is not None, f'No valid take for {cid}'
    score, sim, act_dur, raw_dur, tag, cand_p = best
    final_p = w8 / 'takes' / f'h{cid}.wav'
    final_p.write_bytes(cand_p.read_bytes())
    print(f'h{cid}.wav\tpick={tag}\tact={act_dur:.2f}s\traw={raw_dur:.2f}s\tsim={sim:.4f}\t{text}', flush=True)
    report.append({'id': cid, 'pick': tag, 'act': round(act_dur, 3), 'raw': round(raw_dur, 3), 'sim': round(sim, 4), 'text': text})

(w8 / 'clone_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
