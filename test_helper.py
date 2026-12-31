import subprocess,time,os,glob
R=os.path.dirname(os.path.abspath(__file__))+'/run'; W=R+'/work'; os.makedirs(W,exist_ok=True)
[os.remove(p) for p in glob.glob(W+'/*.txt')+glob.glob(R+'/saved/*.wav')]
from helper import parts,clean
assert clean("I-I came g-gone, prrracticing...now")=="I came gone, practicing... now",clean("I-I came g-gone, prrracticing...now")
assert parts('Hm? You wish to change the name of the airship? Fine.')==['Hm? You wish to change the name of the airship?','Fine.'] or print(parts('Hm? You wish to change the name of the airship? Fine.'))
assert parts('...')==[] and parts('')==[]
touch=lambda:open(W+'/alive.txt','w').close(); touch()
p=subprocess.Popen([R+'/../.venv/bin/python','helper.py'],cwd=R,stderr=subprocess.DEVNULL); t=time.time()
while not os.path.exists(W+'/ready.txt'): time.sleep(.05); assert time.time()-t<30
print('ready %.1fs'%(time.time()-t))
def ask(n,who,s):
    open(W+'/x','w').write(who+'\n'+s); os.rename(W+'/x',W+f'/ask-{n}.txt'); return time.time()
def wait(n,end=True):
    while True:
        try: r=open(W+f'/{n}.txt').read()
        except OSError: r=''
        if ('END' in r) if end else ('.wav' in r or 'END' in r): return r
        time.sleep(.02)
L="My father is a knight! Today he's on holiday, and so we went out for a walk. We came through Victory Arch together."
t=ask(1,'boy',L); wait(1,False); print('first sentence after %.2fs'%(time.time()-t)); r=wait(1); print('all after %.2fs'%(time.time()-t),r.split())
t=ask(2,'boy',L); assert wait(2)==r; print('again: %.2fs'%(time.time()-t))
ask(3,'galka',L); time.sleep(.3); open(W+'/skip.txt','w').write('3'); t=ask(4,'nobody','Skipped on.'); wait(4); print('after skipping: %.2fs'%(time.time()-t),repr(open(W+'/3.txt').read()[-5:]))
ask(5,'moogle','...'); assert wait(5)=='END\n'
os.remove(W+'/ready.txt'); assert p.wait(10)==0; print('closes when told'); print(open(R+'/log.txt').read())
