"""Every word in the game's dialogue that the voice model doesn't know, with how it's said, in models/ffxi-<accent>.txt.  python3 words.py"""
import re,subprocess,collections,os,sys
from dialog import lines
M='models/kokoro-multi-lang-v1_0/'
C=collections.Counter()
for z in list(range(1,299)):
    try: L=lines(z)
    except Exception: continue
    for s in set(L):
        s=re.sub(rb'\x01.\x05[^\x80-\xff]?[\x80-\xff]*|[\x07\x0a\x0b\x0d]|[\x00-\x1f].?|\x7f.',b' ',s).decode('ascii','replace')
        for w in re.findall(r"[A-Za-z][A-Za-z']*",s): C[re.sub(r'([a-z])\1{2,}',r'\1',w.strip("'").lower())]+=1
FRAG=set()
print(len(C),'different words')
MAP=[('t͡ʃ','ʧ'),('d͡ʒ','ʤ'),('tʃ','ʧ'),('dʒ','ʤ'),('eɪ','A'),('aɪ','I'),('aʊ','W'),('ɔɪ','Y'),('oʊ','O'),('əʊ','Q'),('ɚ','əɹ'),('ɜːɹ','ɜɹ'),('ɐ','ə'),('ɬ','l'),('r','ɹ'),('e','ɛ'),('o','ɔ'),('x','k'),('ʔ','t'),('ɾ','T'),('ᵻ','ɪ')]
tok={l.split(' ')[0] for l in open(M+'tokens.txt',encoding='utf8')}
for acc,v in (('gb','en-gb'),('us','en-us')):
    have={l.split(' ')[0] for l in open(M+f'lexicon-{acc}-en.txt',encoding='utf8')}
    new=[w for w,n in C.most_common() if w and w not in have and len(w)>1 and (n>1 or w not in FRAG)]
    out=subprocess.run(['espeak-ng','-q','--ipa','-v',v],input='\n'.join(w+'.' for w in new)+'\n',capture_output=True,text=True).stdout.split('\n')
    out=[o.strip() for o in out if o.strip()]
    if len(out)!=len(new): print('lines differ',len(out),len(new)); out=[subprocess.run(['espeak-ng','-q','--ipa','-v',v,w],capture_output=True,text=True).stdout.strip().replace('\n','') for w in new] if len(new)<9000 else sys.exit('too many')
    fix=dict(l.strip().split(' ',1) for l in open('fixes.txt',encoding='utf8') if l.strip() and l[0]!='#')
    bad=collections.Counter()
    with open(f'models/ffxi-{acc}.txt','w',encoding='utf8') as f:
        for w,p in fix.items(): f.write(w+' '+p+'\n')
        for w,p in zip(new,out):
            if w in fix: continue
            for a,b in MAP: p=p.replace(a,b)
            p=[c for c in p if c!=' ' and c not in '\u200d\u0361\u0303\u0329']; bad.update(c for c in p if c not in tok); p=[c for c in p if c in tok]
            if p: f.write(w+' '+' '.join(p)+'\n')
    print(acc,len(new),'new words, e.g.',new[:14],'unknown sounds',dict(bad))
