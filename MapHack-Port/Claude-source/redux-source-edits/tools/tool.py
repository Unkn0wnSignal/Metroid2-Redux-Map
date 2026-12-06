import re,sys,subprocess,shutil,os,difflib,importlib.util
D='/tmp/claude-0/-home-claude/569070c4-cc4a-5371-9145-634c78963a31/scratchpad/'
sp=importlib.util.spec_from_file_location('dis',D+'dis.py'); src=open(D+'dis.py').read().split("\nif __name__")[0]
ns={}; exec(src,ns)
T52=open(D+'t52.gb','rb').read(); RX=open(D+'redux_base.gb','rb').read()
def romoff(bank,addr): return addr if bank==0 else bank*0x4000+addr-0x4000
def dbtext(bank,a0,a1,indent='    '):
    """emit db lines with disassembly comments for t52 bytes [a0,a1)"""
    out=[];a=a0
    while a<a1:
        n,txt=ns['dis'](T52,romoff(bank,a),0) if False else ns['dis'](T52,a,0) if False else (None,None)
        break
    return out
def dis_bytes(buf,pc):
    n,t=ns['dis'](buf,0,0); return n,t
def emit(bank,a0,a1,comment='',labels=None):
    labels=labels or {}
    lines=[]; a=a0
    while a<a1:
        if a in labels: lines.append(labels[a]+':')
        o=romoff(bank,a); chunk=T52[o:o+3]+b'\0\0\0'
        n,t=ns['dis'](bytearray(chunk),a,a)
        n=min(n,a1-a)
        bs=','.join('$%02X'%x for x in T52[o:o+n])
        lines.append('    db %s ; %s'%(bs,t))
        a+=n
    return lines
