from pathlib import Path
import os, wave
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ.setdefault('HF_HOME', str(Path.home() / '.cache/huggingface'))
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
import mlx.core as mx
import numpy as np
from mlx_audio.tts.utils import load_model

root = Path(__file__).resolve().parent
(root / 'takes').mkdir(exist_ok=True)
model = load_model(os.environ['RBS_VOICE_MODEL'])

cues = [
    ('j01', '努力算什么，终于也发上 YouTube 了。'),
    ('j02a', '我用 AI 做的第一支短视频，'),
    ('j02b1', '从把聊天记录截图丢给 AI 写初稿，'),
    ('j02b2', '到 B 站先上架，一共才一天半。'),
    ('j03n', '回头看看这一天半经历了什么。'),
    ('j05n', '开拍前，我还问了 AI 一句。'),
    ('j13n', '十五积分下去，我想通了。'),
    ('j15n', '开场五条拍完，没分了。'),
    ('j19n', '正好按 AI 排好的分镜，一口气拍了八条。'),
    ('j20n', '不够用，我又登了自己的另一个抖音号。'),
    ('j21n', '有一百积分！'),
    ('j24n', '结果又是限免，又是做任务返分。'),
    ('j26n', '十条拍完一看，居然还剩九十九分。'),
    ('j27n', '我自己都想笑。'),
    ('j28n', '前面省成这样，结果到了录对白，出状况了。'),
]

ins = '用轻松聊天的语气，清晰流畅地说，稍快一点。'
for seed_tag, seed in [('a', 586), ('b', 51)]:
    for key, text in cues:
        out = root / 'takes' / f'{key}_{seed_tag}.wav'
        if out.exists():
            continue
        mx.random.seed(seed)
        aud = [np.asarray(r.audio).reshape(-1) for r in model.generate(
            text=text, voice='vivian', instruct=ins, lang_code='chinese',
            temperature=0.55, top_k=40, top_p=0.94, max_tokens=120, verbose=False
        )]
        sr = 24000
        x = np.concatenate(aud)
        with wave.open(str(out), 'wb') as wf:
            wf.setparams((1, 2, sr, len(x), 'NONE', 'none'))
            wf.writeframes((np.clip(x, -1, 1) * 32765).astype('<i2').tobytes())
