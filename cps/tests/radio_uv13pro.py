# A UV-13 Pro V2 on a pseudo terminal, after what CHIRP's UV-17 Pro driver expects. radio_uv13pro.py memory.img namefile
# What a real one answered to F are the bands; its name comes with M. ID: what it calls itself. RESTART=1: it starts again after the last block of a write. DEAF=n: doesn't answer the first n times.
# CUT=n: stops answering at the nth block written, once
import os,pty,sys,select,tty,time
F,NAME=sys.argv[1:3]; img=bytearray(open(F,'rb').read()[:0x8380]); E=lambda k,d='0':os.environ.get(k,d)
AREAS=[(0,0x8040),(0x9000,0x40),(0xa000,0x2c0),(0xd000,0x40)]; at={}; n=0
for a,k in AREAS:
    for b in range(a,a+k,64): at[b]=n; n+=64
ORDER=list(at); ID=E('ID','UV13S   +L00000').encode()[:15].ljust(15,b'\0'); BANDS=bytes.fromhex('01360174040005200200026003500390'); HI=b'PROGRAMBFNORMALU'; GO=bytes.fromhex('53454e4421050d0101010411080' '50d0d01110f0912091004'+'00')
def mix(b): return bytes(x if k==32 or x in(0,255,k,k^255) else x^k for x,k in((x,b'CO 7'[i%4]) for i,x in enumerate(b)))
m,s=pty.openpty(); tty.setraw(s); log=open(F+'.log','w'); buf=b''; on=0; deaf=int(E('DEAF')); cut=int(E('CUT')); seq=0; open(NAME,'w').write(os.ttyname(s))
def say(t): log.write(t+'\n'); log.flush()
while True:
    if not select.select([m],[],[],1)[0]: continue
    try: buf+=os.read(m,4096)
    except OSError: continue
    while buf:
        if on==0 or buf[:1]==HI[:1]:
            i=buf.find(HI)
            if i<0:
                if len(buf)>64: buf=b''
                break
            buf=buf[i+16:]
            if deaf: deaf-=1; say('deaf'); continue
            on=1; seq=0; os.write(m,b'\x06')
        elif on==1 and buf[:1]==b'F': buf=buf[1:]; on=2; os.write(m,BANDS)
        elif on==2 and buf[:1]==b'M': buf=buf[1:]; on=3; os.write(m,ID)
        elif on==3 and buf[:1]==b'S':
            if len(buf)<25: break
            assert buf[:25]==GO; buf=buf[25:]; on=4; os.write(m,b'\x06'); say('hello')
        elif on==4 and buf[:1]==b'R':
            if len(buf)<4: break
            a,k=buf[1]<<8|buf[2],buf[3]; buf=buf[4:]
            if a in at and k==64: os.write(m,bytes([0x57,a>>8,a&255,k])+mix(img[at[a]:at[a]+64]))
            else: say('bad read %x'%a)
        elif on==4 and buf[:1]==b'W':
            if len(buf)<68: break
            a=buf[1]<<8|buf[2]; d=buf[4:68]; buf=buf[68:]
            if a!=ORDER[seq] or 0: say('out of order %x'%a)
            seq+=1
            if cut and seq==cut: cut=0; on=0; say('cut'); continue
            img[at[a]:at[a]+64]=mix(d); os.write(m,b'\x06')
            if seq==len(ORDER): say('written'); open(F+'.out','wb').write(img); seq=0; on=0 if E('RESTART')=='1' else 4; time.sleep(1.5 if on==0 else 0)
        else: say('unexpected '+buf[:4].hex()+' in state %d'%on); buf=b''
