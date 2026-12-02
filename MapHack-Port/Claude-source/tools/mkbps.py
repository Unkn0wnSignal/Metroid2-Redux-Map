import sys,zlib
def enc(n):
    o=bytearray()
    while True:
        x=n&0x7f;n>>=7
        if n: o.append(x);n-=1
        else: o.append(x|0x80);break
    return bytes(o)
def make(src,tgt):
    p=bytearray(b'BPS1')+enc(len(src))+enc(len(tgt))+enc(0)
    i=0;n=len(tgt)
    while i<n:
        if i<len(src) and src[i]==tgt[i]:
            j=i
            while j<n and j<len(src) and src[j]==tgt[j]: j+=1
            p+=enc(((j-i-1)<<2)|0); i=j
        else:
            j=i
            while j<n and not (j<len(src) and src[j]==tgt[j] and j+3<n and src[j:j+4]==tgt[j:j+4] if j<len(src) else False): j+=1
            if j==i: j=i+1
            p+=enc(((j-i-1)<<2)|1)+bytes(tgt[i:j]); i=j
    p+=zlib.crc32(src).to_bytes(4,'little')+zlib.crc32(tgt).to_bytes(4,'little')
    p+=zlib.crc32(bytes(p)).to_bytes(4,'little')
    return bytes(p)
def apply(src,p):
    def rd(i):
        v=0;s=1
        while True:
            b=p[i];i+=1;v+=(b&0x7f)*s
            if b&0x80:break
            s<<=7;v+=s
        return v,i
    assert p[:4]==b'BPS1'
    assert zlib.crc32(p[:-4])==int.from_bytes(p[-4:],'little'),'patch crc'
    i=4;ss,i=rd(i);ts,i=rd(i);ms,i=rd(i);i+=ms
    assert zlib.crc32(src)==int.from_bytes(p[-12:-8],'little'),'src crc'
    out=bytearray();end=len(p)-12
    while i<end:
        d,i=rd(i);c=d&3;l=(d>>2)+1
        if c==0: out+=src[len(out):len(out)+l]
        elif c==1: out+=p[i:i+l];i+=l
        else: raise SystemExit('unsupported')
    assert len(out)==ts
    assert zlib.crc32(bytes(out))==int.from_bytes(p[-8:-4],'little'),'tgt crc'
    return bytes(out)
if __name__=='__main__':
    s=open(sys.argv[1],'rb').read();t=open(sys.argv[2],'rb').read()
    p=make(s,t);open(sys.argv[3],'wb').write(p)
    assert apply(s,p)==t
    print(sys.argv[3],len(p))
