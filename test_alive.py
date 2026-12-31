"""The program stays while Mistglass renews its file (removed, then renamed, very often), and closes after it stops."""
import subprocess,os,time
R=os.path.dirname(os.path.abspath(__file__))+'/run'; W=R+'/work'; os.makedirs(W,exist_ok=True)
for n in ('ready.txt','skip.txt'):
    if os.path.exists(W+'/'+n): os.remove(W+'/'+n)
for n in ('1.txt','17.txt','ask-3.txt'): open(W+'/'+n,'w').write('left over')
p=subprocess.Popen([R+'/../.venv/bin/python','helper.py'],cwd=R,env=dict(os.environ,VOICES_QUIET='6'),stderr=subprocess.DEVNULL)
def beat():
    open(W+'/alive.new','w').close()
    if os.path.exists(W+'/alive.txt'): os.remove(W+'/alive.txt')
    time.sleep(.004); os.rename(W+'/alive.new',W+'/alive.txt')
t=time.time(); n=0
while time.time()-t<25: beat(); n+=1; time.sleep(.004); assert p.poll() is None,'closed after %.1f s'%(time.time()-t)
assert not [n for n in ('1.txt','17.txt','ask-3.txt') if os.path.exists(W+'/'+n)],'leftovers'
print('leftovers cleared; still there after 25 s and',n,'renewals'); t=time.time(); p.wait(15); print('closed %.1f s after they stopped'%(time.time()-t))
