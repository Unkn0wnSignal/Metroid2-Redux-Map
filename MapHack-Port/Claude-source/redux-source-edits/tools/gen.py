import re,sys,shutil
sys.path.insert(0,'/tmp/w/dr'); import parse
res,pr,pt=parse.analyse()
src='/tmp/w/rx/SRC/maps/doors.asm'
L=open(src).read().split('\n')
start=next(i for i,s in enumerate(L) if s.startswith('door000:'))
blocks=[];labs=[];lines=[]
for idx in range(start,len(L)):
    s=L[idx]
    if re.match(r'door[0-9A-F]{3}:',s.strip()):
        if lines: blocks.append((labs,lines)); labs=[]; lines=[]
        labs.append(s.strip()[:-1])
    elif s.strip() and not s.strip().startswith(';'): lines.append((idx,s))
if labs: blocks.append((labs,lines))
ins={}   # source line idx -> list of new lines (inserted before)
n=0
for labs,lines in blocks:
    i0=int(labs[0][4:],16)
    if i0 not in res: continue
    cr,ct=res[i0]
    k=0  # index into cr
    for c in ct:
        if c[0] in (0xF0,0xF1):
            idx=lines[k][0]
            indent=re.match(r'\s*',lines[k][1]).group(0)
            if c[0]==0xF0: txt=f'{indent}MH_TOKEN_F0 ${c[1]:02X}'
            else: txt=f'{indent}MH_TOKEN_F1 ${c[1]:02X}, ${c[2]:02X}'
            ins.setdefault(idx,[]).append(txt); n+=1
        else: k+=1
out=[]
for i,s in enumerate(L):
    for t in ins.get(i,[]): out.append(t)
    out.append(s)
open('/tmp/w/dr/doors_new.asm','w').write('\n'.join(out))
print('inserted',n,'lines in',len(ins),'places')
