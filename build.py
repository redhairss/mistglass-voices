"""Builds the players' download: dist/mistglass-voices-<version>.zip with one folder, voices.  python3 build.py"""
import os,shutil,zipfile,glob,sys,hashlib
VERSION='0.1.0'; H=os.path.dirname(os.path.abspath(__file__)); O=H+'/build/voices'; M=H+'/models/kokoro-multi-lang-v1_0'
if os.path.isdir(H+'/build'): shutil.rmtree(H+'/build')
os.makedirs(O+'/model')
zipfile.ZipFile(H+'/dl/py.zip').extractall(O)
for w in glob.glob(H+'/dl/*.whl'):
    z=zipfile.ZipFile(w)
    for n in z.namelist():
        if '.data/' in n: 
            tail=n.split('.data/',1)[1].split('/',1)[1]
            if n.endswith('.exe') or not tail or n.endswith('/'): continue
            if not n.endswith('.dll'): continue
            p=O+'/sherpa_onnx/lib/'+os.path.basename(n)
        elif n.startswith(('sherpa_onnx/','sherpa_onnx_core/')) and not n.endswith(('.lib','.h','.exe','/')): p=O+'/'+n
        else: continue
        os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(z.read(n))
for n in ('model.onnx','voices.bin','tokens.txt','lexicon-gb-en.txt','lexicon-us-en.txt','ffxi-gb.txt','ffxi-us.txt','LICENSE'): shutil.copy(M+'/'+n,O+'/model/'+n)
shutil.copytree(M+'/espeak-ng-data',O+'/model/espeak-ng-data')
for n in ('helper.py','voices.py'): shutil.copy(H+'/'+n,O)
for n in ('README.txt','CREDITS.txt','GPL-3.0.txt','my-words-us.txt','my-words-gb.txt'):
    if os.path.exists(H+'/pack/'+n): shutil.copy(H+'/pack/'+n,O)
if '--zip' in sys.argv:
    os.makedirs(H+'/dist',exist_ok=True); f=H+f'/dist/mistglass-voices-{VERSION}.zip'
    with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for d,_,ns in os.walk(O):
            for n in sorted(ns): p=os.path.join(d,n); z.write(p,os.path.relpath(p,H+'/build'))
    print(f,os.path.getsize(f)//1048576,'MB',hashlib.sha256(open(f,'rb').read()).hexdigest())
