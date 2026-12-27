# Stands in for the RT-752's own loader on a pseudo terminal. loader752.py spi4m.bin mcu128k.bin rt752.js namefile
import os,pty,sys,re,select,tty
SPI,MCU,JS,NAME=sys.argv[1:5]; js=open(JS,encoding='utf-8').read()
sf=bytearray(open(SPI,'rb').read()); mcu=bytearray(open(MCU,'rb').read())
RND,CODE,SEQ=(eval(re.search(r'\b%s=Uint8Array.from\((\[.*?\])\)'%n,js)[1]) for n in ('RND','CODE','SEQ'))
be=lambda b:int.from_bytes(b,'big'); chk=lambda b:(0x5aa5+sum(b)).to_bytes(4,'big')
m,s=pty.openpty(); tty.setraw(s); open(NAME,'w').write(os.ttyname(s)); buf=b''
def send(b):
    r=7; o=[r]
    for x in b: o.append((RND[r]+x)&255); r=(r+1)&255
    os.write(m,bytes(o))
while True:
    if not select.select([m],[],[],.004)[0]:
        if buf:
            r=buf[0]; q=bytearray()
            for x in buf[1:]: q.append((x-RND[r])&255); r=(r+1)&255
            buf=b''; c=q[:6].hex()
            if c=='5a335796acbb': send(bytes.fromhex('5a337569cabb'))
            elif c=='5a1322432557': open(SPI+'.out','wb').write(sf); open(MCU+'.out','wb').write(mcu)
            elif c in('5a46998a6ba7','5a4588795296'):
                a,n=be(q[6:10]),be(q[10:12]); mem,b=(sf,a-0x40000) if a>=0x40000 else (mcu,a)
                if c=='5a46998a6ba7':
                    if q[12:16]!=chk(q[6:12]): continue
                    K=33; k=CODE[K]; body=bytes(q[6:12])+bytes((SEQ[v]+RND[i&255]-k)&255 for i,v in enumerate(mem[b:b+n]))+bytes([K]); send(bytes.fromhex('5a6499a8b67a')+body+chk(body))
                else:
                    e=12+n+1
                    if len(q)<e+4 or q[e:e+4]!=chk(q[6:e]): continue
                    k=CODE[q[e-1]]; d=bytes(CODE[(x-RND[i&255]+k)&255] for i,x in enumerate(q[12:12+n]))
                    print('write %06x %d'%(a,n),flush=True)
                    if mem is sf:
                        if b%4096==0: sf[b:b+4096]=b'\xff'*4096
                        for i,v in enumerate(d): sf[b+i]&=v
                    else: mcu[b:b+n]=d
                    send(bytes.fromhex('5a5488972569')+chk(b''))
        continue
    try: buf+=os.read(m,4096)
    except OSError: pass
