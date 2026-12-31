"""Mistglass Voices: reads quest and mission lines aloud. Mistglass starts it and it closes by itself when the game does.
It only looks in its own folder: no internet, nothing sent anywhere.
  work/ask-<n>.txt   from Mistglass: voice, then the line      work/<n>.txt   back: a sound file and its length per sentence, then END
  work/skip.txt      the last line that needn't be said any more
  work/alive.txt     Mistglass touches it every few seconds; when that stops, this closes"""
import os,sys,re,time,wave,array,hashlib,glob,traceback
H=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(H,'work'); K=os.path.join(H,'saved')
from voices import V
QUIET,MOST=int(os.environ.get('VOICES_QUIET',45)),400*1024*1024                     # seconds without Mistglass; how much is kept for next time
def clean(t):
    t=re.sub(r'([a-zA-Z])\1{2,}',r'\1',t)
    t=re.sub(r'\b(\w{1,2})-(?=\1)','',t,flags=re.I)          # g-gone, I-I
    t=re.sub(r'[*~<>\[\]{}|_^#]',' ',t); t=re.sub(r'\.{2,}','... ',t)
    return re.sub(r'\s+',' ',t).strip()
def parts(t):                                    # sentence by sentence, so the first one is heard soon
    out=[]
    for s in re.findall(r'.+?(?:[.!?]+["\')]*(?=\s)|$)',t):
        s=s.strip()
        if not re.search(r'[A-Za-z0-9]',s): continue
        if out and len(out[-1])<25: out[-1]+=' '+s
        else: out.append(s)
    return out
class Voice:
    def __init__(self):
        self.e={}; m=glob.glob(os.path.join(H,'model','model*.onnx')); self.model=m[0] if m else None
    def engine(self,lang):
        if lang not in self.e:
            import sherpa_onnx as s
            D=os.path.join(H,'model'); a=lang[-2:]; j=lambda n:os.path.join(D,n)
            own=os.path.join(H,'my-words-%s.txt'%a); lex=[p for p in (own,j('ffxi-%s.txt'%a),j('lexicon-%s-en.txt'%a)) if os.path.exists(p)]
            self.e[lang]=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(kokoro=s.OfflineTtsKokoroModelConfig(model=self.model,voices=j('voices.bin'),tokens=j('tokens.txt'),
                data_dir=j('espeak-ng-data'),dict_dir=j('dict'),lexicon=','.join(lex)),num_threads=max(1,min(4,(os.cpu_count() or 2)//2)))))
        return self.e[lang]
    def make(self,who,text,path):
        sid,lang,speed,pitch=V[who]; a=self.engine(lang).generate(text,sid=sid,speed=speed/pitch); x=a.samples; n=int(len(x)/pitch)
        if n<100: return 0
        if pitch!=1:
            y=[0.0]*n
            for i in range(n):
                p=i*pitch; k=int(p); f=p-k; y[i]=x[k]*(1-f)+(x[k+1] if k+1<len(x) else 0)*f
            x=y
        top=max(0.05,max(x),-min(x)); g=0.8*32767/top; b=array.array('h',[int(v*g) for v in x])
        with wave.open(path+'.part','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(a.sample_rate); w.writeframes(b.tobytes())
        os.replace(path+'.part',path); return len(x)/a.sample_rate
def length(p):
    with wave.open(p,'rb') as w: return w.getnframes()/w.getframerate()
def answer(v,name,stop=lambda:False):
    with open(name,encoding='utf-8',errors='replace') as f: who,_,text=f.read().partition('\n')
    n=re.search(r'ask-(\d+)\.txt$',name)[1]; os.remove(name); who=who.strip(); who=who if who in V else 'hume_m'
    back=os.path.join(W,n+'.txt')
    with open(back,'w',encoding='utf-8',newline='\n') as f:   # (Windows would write \r\n)
        for s in parts(clean(text)):
            if stop(): f.write('CUT\n'); return
            p=os.path.join(K,hashlib.sha1(repr((V[who],s)).encode()).hexdigest()[:20]+'.wav')
            try: t=length(p); os.utime(p)
            except Exception: t=v.make(who,s,p)
            if t: f.write('%s %d\n'%(os.path.basename(p),t*1000)); f.flush()
        f.write('END\n')
def tidy():
    l=sorted((os.path.getmtime(p),os.path.getsize(p),p) for p in glob.glob(K+'/*.wav')); s=sum(x[1] for x in l)
    for _,n,p in l:
        if s<=MOST: break
        os.remove(p); s-=n
def log(s):
    with open(os.path.join(H,'log.txt'),'a',encoding='utf-8') as f: f.write(time.strftime('%Y-%m-%d %H:%M:%S ')+s+'\n')
def main():
    for d in (W,K): os.makedirs(d,exist_ok=True)
    open(os.path.join(H,'log.txt'),'w').close()
    alive=os.path.join(W,'alive.txt'); start=time.time(); me=os.path.join(W,'ready.txt')
    v=Voice()
    if not v.model: log('the voice files are missing (the model folder): unzip the whole download again'); open(os.path.join(W,'failed.txt'),'w').close(); return 1
    for l in ('en-us','en-gb'): v.engine(l)
    tidy(); mine=str(os.getpid())
    for p in glob.glob(W+'/*.txt'):              # (questions and answers left from an earlier time: their numbers may come again)
        if re.fullmatch(r'(ask-)?\d+\.txt',os.path.basename(p)): os.remove(p)
    with open(me,'w') as f: f.write(mine)
    log('ready in %.1f s'%(time.time()-start)); asks=lambda:sorted(glob.glob(W+'/ask-*.txt'),key=lambda p:int(re.search(r'(\d+)\.txt$',p)[1]))
    def skipped():                               # (you went on: lines up to this one needn't be said any more)
        try:
            with open(os.path.join(W,'skip.txt')) as f: return int(f.read() or 0)
        except (OSError,ValueError): return 0
    seen=start
    while True:
        l=asks()
        if l:
            n=int(re.search(r'(\d+)\.txt$',l[0])[1])
            for p in glob.glob(W+'/[0-9]*.txt'):     # (answers nobody fetched)
                m=re.fullmatch(r'(\d+)\.txt',os.path.basename(p))
                if m and int(m[1])<n-5:
                    try: os.remove(p)
                    except OSError: pass
            try: answer(v,l[0],lambda:skipped()>=n)
            except Exception: log(traceback.format_exc())
        else: time.sleep(0.03)
        try: seen=max(seen,os.path.getmtime(alive))   # (gone for a moment while Mistglass renews it: the last time still counts)
        except OSError: pass
        if time.time()-seen>QUIET: break
        try:
            with open(me) as f:
                if f.read()!=mine: log('another one took over'); return 0
        except OSError: break
    try: os.remove(me)
    except OSError: pass
    log('Mistglass is gone: closed'); return 0
if __name__=='__main__':
    try: sys.exit(main())
    except SystemExit: raise
    except BaseException:
        log(traceback.format_exc()); open(os.path.join(W,'failed.txt'),'w').close(); sys.exit(1)
