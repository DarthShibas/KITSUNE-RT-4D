# session of read+write+verify starting d ms after boot, no browser
import subprocess,os,time,sys,termios,tty,select
os.chdir('/home/claude/emu'); u=open('spi_u2.bin','rb').read()
def go(d,fw='us1.bin',spi='spi_u2.bin',gap=0,pre=True):
    if os.path.exists('pty.name'): os.remove('pty.name')
    p=subprocess.Popen(['./emu890',fw,spi],stdin=subprocess.PIPE,stdout=open('l9.txt','w'),text=True,env={**os.environ,'SFLOG':'1'}); p.stdin.write(f'run {d}\nidle 3\npty\nrun 6000\nsavesf w7.bin\nstat\n'); p.stdin.close()
    while not os.path.exists('pty.name'): time.sleep(.02)
    time.sleep(.05); f=os.open(open('pty.name').read(),os.O_RDWR|os.O_NOCTTY); tty.setraw(f)
    def x(b,n,t=15):
        os.write(f,bytes(b)); r=b''; e=time.time()+t
        while len(r)<n and time.time()<e:
            if select.select([f],[],[],.1)[0]: r+=os.read(f,n-len(r))
        return r
    cs=lambda b:bytes(b)+bytes([sum(b)&255])
    h=x(cs([0x35,0x38,5,0x10]),1,2)
    def rd(): return b''.join(x(cs([0x52,(0x7820+i)>>8,(0x7820+i)&255]),132)[3:131] for i in range(320))
    old=rd() if pre else u[0x3c1000:0x3cb000]; want=bytearray(old); want[0x32]=want[0x32]&15|0x60; want[0x1000+22:0x1000+32]=b'RACE TEST '
    if gap: time.sleep(gap)
    bad=0
    for i in range(320):
        bad+=x(cs(bytes([0x49,i>>8,i&255])+want[i*128:i*128+128]),1)!=b'\6'
    if gap: time.sleep(gap)
    now=rd(); x(cs([0x35,0x38,5,0xee]),0); p.wait(); os.close(f)
    w=open('w7.bin','rb').read()[0x3c1000:0x3cb000]
    return h,'nak',bad,'readback diff',[hex(i) for i in range(40960) if now[i]!=want[i]][:6],'final diff',[hex(i) for i in range(40960) if w[i]!=want[i]][:8]
if __name__=='__main__':
    for d in (600,1500,2500,3200,3600,3800,4000,4400,5000): print(d,go(d))
    print(os.popen("grep -A1 'ipsr=0' l9.txt; tail -1 l9.txt").read())
