import sys,re,shutil,subprocess,os,difflib,importlib
sys.path.insert(0,'/tmp/w/port')
import tool
WD='/tmp/w/rxw'
PATH='/tmp/w/bin:/tmp/claude-0/-home-claude/569070c4-cc4a-5371-9145-634c78963a31/scratchpad/tools/rgbds:'+os.environ['PATH']
sys.path.insert(0,'/tmp/w'); import where
def build(edits):
    if os.path.exists(WD): shutil.rmtree(WD)
    shutil.copytree('/tmp/w/rx',WD)
    by={}
    extra={0:[],1:[]}; subs=[]; gfxp=[]; newf=[]
    for e in edits:
        kind=e[0]
        if kind=='before':
            _,bank,addr,text=e
            f,n=where.line(bank,addr)[0]; by.setdefault(('bank_%s.asm'%f,n),[]).append(text)
        elif kind=='beforeL':
            _,bank,addr,text=e
            f,n=max(where.line(bank,addr),key=lambda x:x[1]); by.setdefault(('bank_%s.asm'%f,n),[]).append(text)
        elif kind=='newfile':
            newf.append(e[1:])
        elif kind=='gfx':
            gfxp.append(e[1:])
        elif kind=='sub':
            _,fnm,old,new=e; subs.append((fnm,old,new))
        elif kind=='append':   # appended at end of file
            _,bank,text=e; extra[bank].append(text)
    for fn in ('bank_000.asm','bank_001.asm','bank_005.asm','bank_006.asm','game.asm'):
        p=WD+'/SRC/'+fn; L=open(p).read().split('\n'); out=[]
        for i,s in enumerate(L):
            for t in by.get((fn,i+1),[]): out.append(t)
            out.append(s)
        for (fnm,old,new) in subs:
            if fnm==fn:
                txt='\n'.join(out); assert txt.count(old)==1,(old,txt.count(old)); out=txt.replace(old,new).split('\n')
        b=0 if fn=='bank_000.asm' else 1
        if fn not in ('bank_000.asm','bank_001.asm'): b=None
        if b is not None: out+=extra[b]
        open(p,'w').write('\n'.join(out)+'\n')
    for (path,off,old,new) in gfxp:
        p=WD+'/SRC/'+path; d=bytearray(open(p,'rb').read()); assert bytes(d[off:off+len(old)])==old,(path,hex(off)); d[off:off+len(new)]=new; open(p,'wb').write(d)
    for (path,content) in newf:
        p=WD+'/SRC/'+path; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(content)
    env=dict(os.environ,PATH=PATH)
    r=subprocess.run('make out/game.o 2>&1 | tail -5; rgblink -n out/w.sym -m out/w.map -o out/w.gbc out/game.o 2>&1 | tail -5',shell=True,cwd=WD,env=env,capture_output=True,text=True)
    print(r.stdout[-1500:])
    return open(WD+'/out/w.gbc','rb').read() if os.path.exists(WD+'/out/w.gbc') else None
def ops(rom,bank,skip_small=True):
    A=rom[bank*0x4000:(bank+1)*0x4000]; B=tool.T52[bank*0x4000:(bank+1)*0x4000]
    sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
    r=[]
    for o in sm.get_opcodes():
        if o[0]=='equal': continue
        if skip_small and o[0]=='replace' and o[2]-o[1]==o[4]-o[3] and o[4]-o[3]<=2: continue
        r.append(o)
    return A,B,r
