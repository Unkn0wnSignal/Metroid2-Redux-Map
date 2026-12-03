import re,sys
D='/tmp/claude-0/-home-claude/569070c4-cc4a-5371-9145-634c78963a31/scratchpad/'
def cmdlen(op):
    if op in(0,1,2): return 8
    if op==0xFF: return 1
    if op==0xF0: return 2
    if op==0xF1: return 3
    h=op>>4
    return {1:1,2:1,3:1,4:2,5:1,6:3,7:1,8:9,9:4,0xA:1,0xB:3,0xC:1,0xD:1}.get(h)
def load():
    r=open(D+'redux_base.gb','rb').read(); t=open(D+'t52.gb','rb').read(); return r,t
def ptrs(rom):
    b=16*0x4000
    return [rom[b+0xAF0+2*i]|rom[b+0xAF0+2*i+1]<<8 for i in range(512)]
def stream(rom,p):
    a=16*0x4000+p-0x4000; c=[]
    while True:
        op=rom[a]; n=cmdlen(op)
        assert n,(hex(p),hex(op))
        c.append(bytes(rom[a:a+n])); a+=n
        if op==0xFF: return c
def analyse():
    r,t=load(); pr=ptrs(r); pt=ptrs(t); end=max(pr)
    res={}
    for i in range(512):
        if pr[i]==end: assert pt[i]==max(pt) ; continue
        cr=stream(r,pr[i]); ct=stream(t,pt[i]); res[i]=(cr,ct)
    return res,pr,pt
if __name__=='__main__':
    res,pr,pt=analyse(); n=0;bad=0
    for i,(cr,ct) in res.items():
        base=[c for c in ct if c[0] not in (0xF0,0xF1)]
        if base!=cr: bad+=1; print('door',hex(i),'differs');
        if len(ct)!=len(cr): n+=1
    print('doors',len(res),'with extra cmds',n,'bad',bad)
