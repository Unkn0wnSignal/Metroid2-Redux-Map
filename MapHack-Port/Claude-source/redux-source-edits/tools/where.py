import re,bisect,sys
S={}
for l in open('/tmp/w/rxi/out/i.sym'):
    m=re.match(r'([0-9a-f]{2}):([0-9a-f]{4}) .*\.zzL(\d{3})_(\d+)$',l.strip())
    if m: S.setdefault((int(m.group(1),16),int(m.group(2),16)),[]).append((m.group(3),int(m.group(4))))
def line(bank,addr):
    return S.get((bank,addr))
def ctx(bank,addr,before=3,after=3):
    r=line(bank,addr)
    if not r: return 'no exact boundary at %04x'%addr
    f,n=r[0]
    L=open('/tmp/w/rx/SRC/bank_%s.asm'%f).read().split('\n')
    return '\n'.join('%5d %s%s'%(i+1,'>>' if i+1==n else '  ',L[i]) for i in range(n-1-before,n-1+after))
if __name__=='__main__':
    b=int(sys.argv[1],16); a=int(sys.argv[2],16); print(ctx(b,a))
