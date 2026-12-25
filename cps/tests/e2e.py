import subprocess,time,os,sys,re
from playwright.sync_api import sync_playwright
E='/home/claude/rt4d/emu'; os.chdir(E)
def emu(exe,script,fw,sp):
    if os.path.exists('pty.name'): os.remove('pty.name')
    p=subprocess.Popen([exe,fw,sp],stdin=subprocess.PIPE,stdout=open('l.txt','w'),text=True); p.stdin.write(script); p.stdin.close()
    while not os.path.exists('pty.name'): time.sleep(.2)
    time.sleep(.5); return p,open('pty.name').read()
mode=sys.argv[1]
if mode=='rw': r,pt=emu('./emu4d','key DOWN 3500 10\npty\nshot s0.ppm\nrun 9000\nshot s1.ppm\nsavesf r4.bin\nstat\n','k1.bin','r1.bin')
else: r,pt=emu('./emu4l','ptt 1\nrun 300\nptt 0\npty\nsavefl fl.bin\ncut\nrun 9000\nshot s0.ppm\nsavesf r5.bin\nstat\n','old.bin','user.bin')
s=subprocess.Popen(['perl','/home/claude/rt4d/cps/res/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':pt,'KITSUNE_STORE':'/tmp/kbk'},stdout=subprocess.PIPE,text=True)
url=s.stdout.readline().strip()
with sync_playwright() as P:
    b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1240,'height':760}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    pg.goto(url); pg.select_option('#radio','rt4d'); pg.screenshot(path='c0.png'); t=time.time()
    if mode=='rw':
        pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('tbody tr',timeout=120000); print('read %.1fs'%(time.time()-t), pg.inner_text('.bar span'))
        img=bytes(pg.evaluate('Array.from(img)')); f=open('user.4rdmf','rb').read(); print('image same as backup',img==f)
        pg.click('tbody tr:nth-child(2)'); pg.screenshot(path='c1.png')
        i=pg.locator('aside input').first; i.fill('KITSUNE TEST'); i.press('Tab'); 
        pg.locator('aside fieldset input').nth(1).fill('147.555'); pg.locator('aside fieldset input').nth(1).press('Tab')
        pg.click('nav >> text=Zones'); pg.click('tbody tr:nth-child(1)'); pg.locator('aside button[aria-label=Remove]').first.click(); pg.screenshot(path='c2.png')
        t=time.time(); pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=Done',timeout=300000); print('write %.1fs'%(time.time()-t)); print(pg.inner_text('#dlg')); pg.screenshot(path='c3.png')
        want=bytes(pg.evaluate('Array.from(img)')); pg.click('dialog >> text=Done')
        open('want.4rdmf','wb').write(want)
    else:
        pg.click('nav >> text=Firmware'); pg.screenshot(path='c4.png'); pg.click('button:has-text("Install KITSUNE v1.2")'); pg.click('dialog >> text=Continue')
        pg.wait_for_selector('dialog >> text=/^(Done|OK)$/',timeout=300000); print('flash %.1fs'%(time.time()-t)); print(pg.inner_text('#dlg')); pg.screenshot(path='c5.png'); pg.click('dialog button.go')
    print('errors',errs); pg.close(); b.close()
r.wait(); time.sleep(6); print('helper exited',s.poll()); print(open('l.txt').read())
