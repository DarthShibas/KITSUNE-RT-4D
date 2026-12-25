import subprocess,time,os,sys
from playwright.sync_api import sync_playwright
os.chdir('/home/claude/emu'); mode=sys.argv[1]
def emu(script,fw,sp,env={}):
    if os.path.exists('pty.name'): os.remove('pty.name')
    p=subprocess.Popen(['./emu890',fw,sp],stdin=subprocess.PIPE,stdout=open('l8.txt','w'),text=True,env={**os.environ,**env}); p.stdin.write(script); p.stdin.close()
    while not os.path.exists('pty.name'): time.sleep(.2)
    time.sleep(.3); return p,open('pty.name').read()
LD='/home/claude/ref/OEFW-community_RT-890-custom-firmware/bootloader/rt890_bootloader_0x08000000.bin'
if mode=='rw': r,pt=emu('run 4000\nshot s0.ppm\npty\nrun 4000\nshot s1.ppm\nsavesf w8.bin\nstat\n','../mika/MIKA_v2.1_RT-890.bin',sys.argv[2] if len(sys.argv)>2 else 'spi_u2.bin')
elif mode=='fl': r,pt=emu('side 1\nreset\nrun 300\nside 0\npty\nsavefl fl8.bin\nrun 6000\nshot s2.ppm\nsavesf w9.bin\nstat\n',os.environ.get('FW','us1.bin'),'spi_u2.bin',{'LDR':LD})
elif mode=='bk': r,pt=emu('run 6000\npty\nstat\n','../mika/MIKA_v2.1_RT-890.bin','spi_u2.bin')
elif mode=='norm': r,pt=emu('run 4000\nidle 3\npty\nsavefl fl8.bin\nstat\n','r3.bin','spi_u2.bin',{'LDR':LD})
s=subprocess.Popen(['perl','/home/claude/rt4d/cps/res/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':pt,'KITSUNE_STORE':'/tmp/kbk8'},stdout=subprocess.PIPE,text=True); url=s.stdout.readline().strip()
with sync_playwright() as P:
    b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1240,'height':760}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    pg.goto(url); pg.select_option('#radio','rt890'); t=time.time()
    if mode=='rw':
        src=open(sys.argv[2] if len(sys.argv)>2 else 'spi_u2.bin','rb').read()[0x3c1000:0x3cb000]
        pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('tbody tr',timeout=120000); print('read %.1fs'%(time.time()-t),pg.inner_text('.bar span'))
        img=bytes(pg.evaluate('Array.from(img)')); print('bytes differing from SPI before boot',[hex(i) for i in range(40960) if img[i]!=src[i]][:20])
        pg.click('tbody tr:nth-child(1)')
        def fill(l,v):
            e=pg.locator(f'aside label:has-text("{l}") input, aside label:has-text("{l}") + input').first; e.fill(v); e.press('Tab')
        i=pg.locator('aside input').first; i.fill('MIKA TEST'); i.press('Tab')
        pg.evaluate("()=>{const c=getCh(0);c.perm=1;c.rx=14655500;c.lists=5;setCh(0,c);touch();draw()}")
        pg.click('nav >> text=Settings'); pg.locator('.set select').nth(0).select_option('6'); pg.click('nav >> text=Channels')
        for how in ('channels','all'):
            t=time.time(); pg.click('header >> text=Write radio'); pg.wait_for_selector('dialog select'); pg.select_option('dialog select',how); pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=/backed up first/'); pg.click('dialog >> text=Continue')
            pg.wait_for_selector('dialog >> text=/^(Done|OK)$/',timeout=200000); print(how,'%.1fs'%(time.time()-t),pg.inner_text('#dlg')[:300].replace('\n',' | ')); pg.screenshot(path='c8.png'); pg.click('dialog button.go'); time.sleep(float(os.environ.get("GAP","4")))
            if how=='channels':
                pass
        open('want8.bin','wb').write(bytes(pg.evaluate('Array.from(img)'))); pg.evaluate("dirty=false;keep()")
    elif mode=='bk':
        pg.click('nav >> text=Firmware'); pg.click('text=Back up 4 MB'); pg.click('dialog >> text=Continue'); pg.wait_for_timeout(9000); print(pg.inner_text('#dlg')); pg.wait_for_selector('dialog >> text=Backup complete',timeout=560000); print('%.1fs'%(time.time()-t),pg.inner_text('#dlg'))
    else:
        pg.click('nav >> text=Firmware'); pg.click('button:has-text("Install MIKA v2.1")'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/',timeout=300000); print('%.1fs'%(time.time()-t),pg.inner_text('#dlg')); pg.screenshot(path='c9.png')
    print('errors',errs); pg.close(); b.close()
r.wait(); s.kill(); print(open('l8.txt').read())
