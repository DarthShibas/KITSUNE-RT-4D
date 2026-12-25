# The update mode of a UV60D on a pseudo terminal. loader_uv60d.py out.bin namefile   (DROP=n loses every n-th answer, V=loader version)
import os,pty,sys,select,tty,time
O,NAME=sys.argv[1:3]; XO=bytes([0x16,0x6c,0x14,0xe6,0x2e,0x91,0x0d,0x40,0x21,0x35,0xd5,0x40,0x13,0x03,0xe9,0x80]); x=lambda b:bytes(v^XO[i%16] for i,v in enumerate(b))
def crc(b):
    c=0
    for v in b:
        c^=v<<8
        for _ in range(8): c=((c<<1)^0x1021 if c&0x8000 else c<<1)&0xffff
    return c
m,s=pty.openpty(); tty.setraw(s); open(NAME,'w').write(os.ttyname(s)); buf=b''; V=os.environ.get('V','2.00.06').encode(); drop=int(os.environ.get('DROP','0')); last=0; busy=False; fw=bytearray(b'\xff'*0xf000); n=0; seen=set(); log=open(O+'.log','w')
def send(p): os.write(m,b'\xab\xcd'+len(p).to_bytes(2,'little')+x(p+b'\xff\xff')+b'\xdc\xba')
while True:
    if not busy and time.time()-last>.2: last=time.time(); send(b'\x18\x05\x20\x00\x01\x02\x02\x06\x1cSPJ7G\xff\x0f\x8c\0S\0'+V.ljust(16,b'\0'))
    if not select.select([m],[],[],.05)[0]: continue
    try: buf+=os.read(m,4096)
    except OSError: continue
    while True:
        i=buf.find(b'\xab\xcd')
        if i<0 or len(buf)<i+8: break
        L=int.from_bytes(buf[i+2:i+4],'little')
        if len(buf)<i+L+8: break
        p,t=x(buf[i+4:i+L+6]),buf[i+L+6:i+L+8]; buf=buf[i+L+8:]
        if t!=b'\xdc\xba' or crc(p[:L])!=int.from_bytes(p[L:L+2],'little'): log.write('bad\n'); log.flush(); continue
        n+=1
        if p[:2]==b'\x30\x05': log.write('version %r\n'%p[4:20]); last=0
        elif p[:2]==b'\x19\x05':
            busy=True; a=p[8]<<8|p[9]; end=p[10]<<8|p[11]; k=p[12]<<8|p[13]; assert L==272 and k==256 and p[2:8]==b'\x0c\x01\x8a\x8d\x9f\x1d'
            fw[a:a+k]=p[16:16+k]; seen.add(a); open(O,'wb').write(fw[:end])
            if len(seen)*256==end: log.write('all %d\n'%len(seen))
            if not(drop and n%drop==0): send(b'\x1a\x05\x08\x00'+p[4:8]+p[8:10]+b'\0\0')
        log.flush()
