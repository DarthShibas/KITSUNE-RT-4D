# RT-752 over the cable, with loader752.py as the radio. cable752.py spi4m.bin mcu128k.bin
import subprocess,os,sys,time,glob,shutil
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__)); C=os.path.dirname(H); SPI,MCU=map(os.path.abspath,sys.argv[1:3]); JS=C+'/radios/rt752.js'; T='/tmp/t752'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); os.chdir(T)
shutil.copy(SPI,'s'); shutil.copy(MCU,'m'); rd=lambda f:open(f,'rb').read()
L=subprocess.Popen([sys.executable,H+'/loader752.py','s','m',JS,'n'],stdout=open('log','w'))
while not os.path.exists('n') or not rd('n'): time.sleep(.1)
S=subprocess.Popen(['perl',C+'/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':open('n').read(),'KITSUNE_STORE':T+'/store'},stdout=subprocess.PIPE,text=True); url=S.stdout.readline().strip()
with sync_playwright() as P:
    b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1240,'height':760}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(url); pg.select_option('#radio','rt752')
    def fin(ms=600000): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/',timeout=ms); r=pg.inner_text('#dlg')[:170].replace('\n',' | '); pg.click('dialog button.go'); return r
    pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('tbody tr',timeout=60000); print('read:',pg.inner_text('.bar span'),'rows',pg.locator('tbody tr').count())
    raw=pg.evaluate("Array.from(img)"); a=rd(SPI); print('exact:',bytes(raw)==a[0x8000:0x9f40]+a[0xa000:0xbf40]+a[0x4000:0x4400]+a[0x9f40:0xa000]+a[0xbf40:0xc000])
    pg.evaluate("()=>{setCh(511,{name:'LAST ONE',rx:14658000,tx:14658000,perm:0,mode:'FM',narrow:false,rxt:'',txt:'100.0',high:true,scan:true});swapCh2=R.swapCh(0,505);touch();draw()}") if False else pg.evaluate("()=>{setCh(511,{name:'LAST ONE',rx:14658000,tx:14658000,perm:0,mode:'FM',narrow:false,rxt:'',txt:'100.0',high:true,scan:true});R.swapCh(2,505);touch();draw()}")
    print('505:',pg.evaluate("[hasCh(505),getCh(505).name,hasCh(2)]")); pg.locator('tr[data-i="511"]').click(); pg.screenshot(path='cps.png')
    f=pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"); print('file:',len(f),pg.evaluate("f=>{const p=R.parse(new Uint8Array(f));return p.img.every((x,i)=>x===img[i])}",f)); open('file.img','wb').write(bytes(f))
    pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); print(fin())
    pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); print(fin())
    pg.click('nav >> text=Firmware'); pg.click('button:has-text("Install MIKA")'); pg.click('dialog >> text=Continue'); print(fin()); print('page errors',errs)
S.kill(); time.sleep(.3); L.kill(); s,m=rd('s.out'),rd('m.out')
print('changed slots',[hex(x) for x in sorted({i//32*32 for i in range(4<<20) if s[i]!=a[i]})],'firmware exact',m[0x2000:]==rd(glob.glob(C+'/firmware/MIKA*752.bin')[0]),'loader untouched',m[:0x2000]==rd(MCU)[:0x2000])
