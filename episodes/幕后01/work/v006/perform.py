from pathlib import Path
import sys,time,wave,os
from cues import *
os.chdir(root)
os.environ['HF_HUB_OFFLINE']='1'
os.environ.setdefault('HF_HOME', str(Path.home()/'.cache/huggingface'))
os.environ['TOKENIZERS_PARALLELISM']='false'
import mlx.core as mx
import numpy as np
from mlx_audio.tts.utils import load_model
print('Loading local voice',flush=True)
model=load_model(os.environ['RBS_VOICE_MODEL'])
print('Model ready',flush=True)
def produce(i,prefix='a',voice='vivian',seed=506):
 a,b,t,d=cue(i)
 path=Path(f'takes/{prefix}{i:02}.wav')
 path.parent.mkdir(exist_ok=True)
 if path.exists():return
 mx.random.seed(seed if prefix in 'defghjk' else seed+i)
 ins='年轻女性自然普通话，像私下给好朋友讲自己的糗事，语速轻快，口语化。'+d
 if prefix=='c':ins='年轻女生，随口聊天，轻松自然，带一点幽默感。'+d
 if prefix in ['d','e','f','g']:ins='自然普通话，跟朋友分享自己第一次做动画的趣事。年轻女声，轻松带笑，口语化，语速稍快，吐字清楚。'
 if prefix in ['h','j']:ins='用轻松聊天的语气，清晰流畅地说，稍快一点。'
 if prefix in ['k','l']:ins=None
 if prefix in ['k','l'] and i==39:t='即梦会员加充值，我花了，'
 if prefix in ['k','l'] and i==37:t='嗯，破袖子也算。'
 if prefix in ['k','l'] and i==22:t='默认出四张图，我愣是改成了一张。'.replace('了','')
 if prefix in ['m','n','o']:
  ins={'m':'年轻女性，普通话，像在给朋友讲段子，语速快，连贯自然。','n':'语速快，轻松活泼，自然流畅，清晰的普通话。','o':'用轻松聊天的语气，清晰流畅地说，稍快一点。'}[prefix]
  t={39:'即梦会员加充值我花了，',22:'默认出四张图我愣是改成一张。',12:'哎，你往哪儿撸呢？',41:'他们在等兔子弟救场，',42:'我在等零点。',5:'开拍前我还问了它一句。'}.get(i,t)
 start=time.time()
 aud=[]
 for r in model.generate(text=t,voice=voice,instruct=ins,lang_code='chinese',temperature=.55 if prefix in 'defghjk' else .68,top_k=40,top_p=.94,max_tokens=120,verbose=False):
  aud.append(np.asarray(r.audio).reshape(-1))
 sr=r.sample_rate
 x=np.concatenate(aud)
 with wave.open(str(path),'wb') as w:
  w.setparams((1,2,sr,len(x),'NONE','none'))
  w.writeframes((np.clip(x,-1,1)*32765).astype('<i2').tobytes())
 print(path,'%.2fs'%(len(x)/sr),'%.1fs'%(time.time()-start),t,flush=True)
if __name__ != '__main__':pass
elif sys.argv[1]=='test':
 for voice,p in [('vivian','a'),('serena','b')]:
  for i in (0,42,9):produce(i,p,voice)
else:
 p,v,s=sys.argv[1:4]
 for i in (map(int,sys.argv[4:]) if sys.argv[4:] else acting):
  produce(i,p,v,int(s))
