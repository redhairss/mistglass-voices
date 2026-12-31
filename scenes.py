"""Which scenes (area, number) belong to a quest or a mission, read from the server's own quest and mission scripts.  python3 scenes.py SERVER OUT.lua"""
import re,sys,os,collections
S=sys.argv[1]; Z={}
for l in open(S+'/scripts/enum/zone.codegen.lua',encoding='utf8'):
    m=re.match(r"\s*(\w+)\s*=\s*(\d+)",l)
    if m: Z[m[1]]=int(m[2])
out=collections.defaultdict(set); lost=[]; files=0
for top in ('quests','missions'):
    for d,_,ns in os.walk(f'{S}/scripts/{top}'):
        for n in ns:
            if not n.endswith('.lua'): continue
            files+=1; z=None; into=False
            for l in open(os.path.join(d,n),encoding='utf8',errors='replace'):
                l=re.sub(r'--.*','',l)
                m=re.search(r'\[\s*xi\.zone\.(\w+)\s*\]\s*=',l)
                if m: z=Z.get(m[1])
                ids=[int(x) for x in re.findall(r'(?:[eE]vent|cutscene|startCutscene|startOptionalCutscene|progressCutscene|priorityEvent|replaceEvent|importantEvent)\(\s*(\d+)',l)]
                m=re.match(r'\s*\[\s*(\d+)\s*\]\s*=\s*(?:function|quest|mission)',l)
                if m: ids.append(int(m[1]))
                ids+=[int(x) for m in re.findall(r'(?:[eE]vent|[cC]utscene)\(([^)]*\band\s+\d+\s+or\s+\d+)',l) for x in re.findall(r'\b(\d+)\b',m)]
                if 'onZoneIn' in l: into=True
                elif re.match(r'\s*on\w+\s*=|\s*\[',l): into=False
                m=re.search(r'\breturn\s+(\d+)\b',l)
                if into and m: ids.append(int(m[1]))
                if ids and z is None: lost.append((n,l.strip()[:90]))
                elif ids: out[z].update(ids)
# older quest givers have it all in their own script, and some missions start in the area's: every scene there that isn't a shop's or a guard's
dirs={n.lower().replace('_',''):i for n,i in Z.items()}; old=0; more=0
QM=re.compile(r'xi\.quest\.id|addQuest|completeQuest|getQuestStatus|hasCompletedQuest|getCurrentMission|addMission|completeMission|hasCompletedMission|xi\.mission\.id')
for zone in sorted(os.listdir(S+'/scripts/zones')):
    z=dirs.get(zone.lower().replace('_','').replace("'",'').replace('-','').replace('[','').replace(']','')); d=f'{S}/scripts/zones/{zone}'
    for p in [d+'/Zone.lua']+[f'{d}/npcs/{n}' for n in (os.listdir(d+'/npcs') if os.path.isdir(d+'/npcs') else [])]:
        if not p.endswith('.lua') or not os.path.exists(p): continue
        s=re.sub(r'--.*','',open(p,encoding='utf8',errors='replace').read())
        if not QM.search(s) or re.search(r'xi\.(conquest|homepoint|survivalGuide|unity|dynamis|besieged)\.',s): continue
        ids={int(x) for x in re.findall(r'(?:startEvent|startCutscene|startOptionalCutscene|startEventString)\(\s*(\d+)',s)}
        ids|={int(x) for m in re.findall(r'(?:startEvent|startCutscene)\(([^)]*\band\s+\d+\s+or\s+\d+)',s) for x in re.findall(r'\b(\d+)\b',m)}
        ids|={int(x) for x in re.findall(r'csid\s*==\s*(\d+)',s)}
        if p.endswith('Zone.lua'): ids|={int(x) for x in re.findall(r'\bcs\s*=\s*(\d+)',s)}
        if not ids: continue
        if z is None: print('no area for',zone); continue
        old+=1; more+=len(ids-out[z]); out[z]|=ids
print(old,'older scripts,',more,'more scenes')
print(files,'files,',len(out),'areas,',sum(map(len,out.values())),'scenes; without an area:',len(lost)); print(*lost[:12],sep='\n')
if len(sys.argv)>2:
    with open(sys.argv[2],'w') as f:
        f.write('-- Made by scenes.py from the server\'s quest and mission scripts: the scenes that belong to one, per area.\nreturn {\n')
        for z in sorted(out): f.write('    [%d] = { %s },\n'%(z,', '.join('[%d]=1'%i for i in sorted(out[z]))))
        f.write('}\n')
