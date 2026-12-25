# A UV60D on a pseudo terminal, after egzumer's app/uart.c. radio_uv60d.py eeprom.bin namefile
import os,pty,sys,select,tty
F,NAME=sys.argv[1:3]; ee=bytearray(open(F,'rb').read()[:0x2000])
XO=bytes([0x16,0x6c,0x14,0xe6,0x2e,0x91,0x0d,0x40,0x21,0x35,0xd5,0x40,0x13,0x03,0xe9,0x80]); x=lambda b:bytes(v^XO[i%16] for i,v in enumerate(b))
def crc(b):
    c=0
    for v in b:
        c^=v<<8
        for _ in range(8): c=((c<<1)^0x1021 if c&0x8000 else c<<1)&0xffff
    return c
m,s=pty.openpty(); tty.setraw(s); open(NAME,'w').write(os.ttyname(s)); buf=b''; stamp=None; enc=True; log=open(F+'.log','w'); drop=int(os.environ.get('DROP','0')); n=0
def send(p):
    f=bytes([XO[len(p)%16]^255,XO[(len(p)+1)%16]^255]) if enc else b'\xff\xff'
    os.write(m,b'\xab\xcd'+len(p).to_bytes(2,'little')+(x(p) if enc else p)+f+b'\xdc\xba')
while True:
    if not select.select([m],[],[],1)[0]: continue
    try: buf+=os.read(m,4096)
    except OSError: continue
    while True:
        i=buf.find(b'\xab\xcd')
        if i<0 or len(buf)<i+8: break
        L=int.from_bytes(buf[i+2:i+4],'little')
        if L+8>256: buf=buf[i+2:]; log.write('too long\n'); break
        if len(buf)<i+L+8: break
        p,t=buf[i+4:i+L+6],buf[i+L+6:i+L+8]; buf=buf[i+L+8:]
        if t!=b'\xdc\xba': log.write('bad end\n'); continue
        if p[:2]==b'\x14\x05': enc=False
        if p[:2]==b'\x02\x69': enc=True
        if enc: p=x(p)
        if crc(p[:L])!=int.from_bytes(p[L:],'little'): log.write('bad crc\n'); continue
        n+=1
        if drop and n%drop==0: continue
        c=int.from_bytes(p[:2],'little'); d=p[4:L]
        if c==0x514: stamp=d[:4]; send(b'\x15\x05\x24\x00'+b'EGZUMER v0.22'.ljust(16,b'\0')+bytes([int(os.environ.get('LOCK','0')),0,0,0])+bytes(16))
        elif c==0x51b and d[4:8]==stamp: a,k=int.from_bytes(d[:2],'little'),d[2]; send(b'\x1c\x05'+(k+4).to_bytes(2,'little')+d[:2]+bytes([k,0])+ee[a:a+k])
        elif c==0x51d and d[4:8]==stamp:
            a,k=int.from_bytes(d[:2],'little'),d[2]; w=d[8:8+k]; log.write('write %04x %d\n'%(a,k))
            for j in range(0,k//8*8,8): ee[a+j:a+j+8]=w[j:j+8]
            send(b'\x1e\x05\x02\x00'+d[:2])
        elif c==0x5dd: log.write('restart\n'); open(F+'.out','wb').write(ee)
        log.flush()
