import sherpa_onnx as s,re,os,numpy as np,time
from voices import V
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/models/kokoro-multi-lang-v1_0'; E={}
def engine(lang,th=4):
    if lang not in E:
        E[lang]=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=D+'/model.onnx',voices=D+'/voices.bin',tokens=D+'/tokens.txt',data_dir=D+'/espeak-ng-data',dict_dir=D+'/dict',lexicon=f"{H}/models/ffxi-{lang[-2:]}.txt,{D}/lexicon-{lang[-2:]}-en.txt"),num_threads=th)))
    return E[lang]
def clean(t):
    t=re.sub(r'([a-zA-Z])\1{2,}',r'\1',t)             # prrracticing, Starrr
    t=re.sub(r'\b(\w{1,2})-(?=\1)',r'\1, ',t,flags=re.I)   # I-I, g-gone: a small stumble
    return re.sub(r'\s+',' ',t).strip()
def say(who,text):
    sid,lang,speed,pitch=V[who]; a=engine(lang).generate(clean(text),sid=sid,speed=speed/pitch)
    x=np.array(a.samples,dtype=np.float32); n=int(len(x)/pitch); y=np.interp(np.arange(n)*pitch,np.arange(len(x)),x).astype(np.float32)
    return y*(0.8/max(0.05,np.abs(y).max())),a.sample_rate
