import sys
R=['b','c','d','e','h','l','[hl]','a'];RR=['bc','de','hl','sp'];RP=['bc','de','hl','af'];CC=['nz','z','nc','c']
ALU=['add a,','adc a,','sub ','sbc a,','and ','xor ','or ','cp ']
def dis(d,pc,base=0):
    o=d[pc-base];n1=d[pc-base+1] if pc-base+1<len(d) else 0;n2=d[pc-base+2] if pc-base+2<len(d) else 0
    w=n1|n2<<8
    if o==0xcb:
        c=n1;r=R[c&7];k=c>>6;b=(c>>3)&7
        t=['rlc','rrc','rl','rr','sla','sra','swap','srl'][b] if k==0 else ['','bit %d,'%b,'res %d,'%b,'set %d,'%b][k]
        return 2,f'{t} {r}'.replace('  ',' ')
    if o<0x40:
        h=o&7;q=o>>4
        if o==0:return 1,'nop'
        if o==8:return 3,f'ld [${w:04x}],sp'
        if o==0x10:return 2,'stop'
        if o==0x18:return 2,'jr $%04x'%(pc+2+(n1-256 if n1>127 else n1))
        if o in(0x20,0x28,0x30,0x38):return 2,'jr %s,$%04x'%(CC[(o>>3)&3],pc+2+(n1-256 if n1>127 else n1))
        if h==1:return (3,f'ld {RR[q]},${w:04x}') if not o&8 else (1,f'add hl,{RR[q]}')
        if h==2:
            m=['[bc]','[de]','[hl+]','[hl-]'][q];return 1,(f'ld {m},a' if not o&8 else f'ld a,{m}')
        if h==3:return 1,('inc ' if not o&8 else 'dec ')+RR[q]
        if h==4:return 1,'inc '+R[o>>3]
        if h==5:return 1,'dec '+R[o>>3]
        if h==6:return 2,f'ld {R[o>>3]},${n1:02x}'
        return 1,['rlca','rrca','rla','rra','daa','cpl','scf','ccf'][o>>3&7]
    if o<0x80:return 1,('halt' if o==0x76 else f'ld {R[(o>>3)&7]},{R[o&7]}')
    if o<0xc0:return 1,ALU[(o>>3)&7]+R[o&7]
    h=o&7
    if h==0:
        if o in(0xc0,0xc8,0xd0,0xd8):return 1,'ret '+CC[(o>>3)&3]
        if o==0xe0:return 2,f'ldh [$ff{n1:02x}],a'
        if o==0xf0:return 2,f'ldh a,[$ff{n1:02x}]'
        if o==0xe8:return 2,f'add sp,{n1}'
        return 2,f'ld hl,sp+{n1}'
    if h==1:
        if o in(0xc9,):return 1,'ret'
        if o==0xd9:return 1,'reti'
        if o==0xe9:return 1,'jp hl'
        if o==0xf9:return 1,'ld sp,hl'
        return 1,('pop '+RP[(o>>4)&3])
    if h==2:
        if o in(0xc2,0xca,0xd2,0xda):return 3,f'jp {CC[(o>>3)&3]},${w:04x}'
        if o==0xe2:return 1,'ld [c],a'
        if o==0xf2:return 1,'ld a,[c]'
        if o==0xea:return 3,f'ld [${w:04x}],a'
        return 3,f'ld a,[${w:04x}]'
    if h==3:
        if o==0xc3:return 3,f'jp ${w:04x}'
        return 1,'di' if o==0xf3 else 'ei'
    if h==4:return 3,f'call {CC[(o>>3)&3]},${w:04x}'
    if h==5:
        if o==0xcd:return 3,f'call ${w:04x}'
        return 1,'push '+RP[(o>>4)&3]
    if h==6:return 2,ALU[(o>>3)&7]+f'${n1:02x}'
    return 1,f'rst ${o&0x38:02x}'
if __name__=='__main__':
    f=open(sys.argv[1],'rb').read();bank=int(sys.argv[2]);a=int(sys.argv[3],16);n=int(sys.argv[4],16)
    off=0 if bank==0 else bank*0x4000-0x4000
    pc=a
    while pc<a+n:
        l,t=dis(f,pc+ (off if bank else 0),0) if False else dis(f[off:] if bank else f,pc,0)
        print('%02x:%04x  %s'%(bank,pc,t));pc+=l
