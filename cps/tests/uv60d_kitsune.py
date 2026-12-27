# The program against KITSUNE itself in the emulator: read, change settings, buttons and zones, write, restart
import subprocess,os,re,sys,time,shutil
from playwright.sync_api import sync_playwright
from uv60d_keys import image,E,B
C=os.environ.get('CPS',os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T='/tmp/e60'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); os.chdir(T); rd=lambda f:open(f,'rb').read()
open('a.img','wb').write(image(zones={1:1,2:3})); 
L=subprocess.Popen([E,B,'a.img'],stdin=subprocess.PIPE,stdout=open('emu.log','w'),text=True); L.stdin.write('run 4000\nsave before.bin\npty 45\nsave after.bin\nrun 6000\nshot after.ppm\nkey 1 900\nshot k1.ppm\nstat\n'); L.stdin.close()
while not os.path.exists('pty.name') or not rd('pty.name'): time.sleep(.1)
S=subprocess.Popen(['perl',C+'/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':open('pty.name').read(),'KITSUNE_STORE':T+'/store'},stdout=subprocess.PIPE,text=True); url=S.stdout.readline().strip()
with sync_playwright() as P:
    b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1240,'height':900}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(url); pg.select_option('#radio','uv60d')
    def fin(ms=90000): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/',timeout=ms); r=pg.inner_text('#dlg')[:200].replace('\n',' | '); pg.click('dialog button.go'); return r
    pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('#file:has-text("UV60D 2")',timeout=60000)
    print('read exact:',bytes(pg.evaluate("Array.from(img)"))==rd('before.bin')[:0x2000]); pg.screenshot(path='ch.png')
    for t in('Zones','Settings','Buttons'): pg.click('nav >> text='+t); pg.screenshot(path=t+'.png')
    pg.click('nav >> text=Settings'); h=pg.evaluate("document.querySelector('.page').scrollHeight"); pg.set_viewport_size({'width':1240,'height':h+140}); pg.screenshot(path='Settings.png'); pg.set_viewport_size({'width':1240,'height':900})
    def setv(label,v):
        q=pg.locator('fieldset >> text=/^'+re.escape(re.sub(r'  \(menu.*','',label))+r'(  \(menu \d+\))?$/'); f=q.first.evaluate_handle("e=>{let n=e.nextElementSibling;return (e.querySelector('select,input')||n.matches('select,input')&&n||n.querySelector('select,input'))}").as_element()
        t=f.evaluate("e=>e.tagName+(e.type||'')")
        if t.startswith('SELECT'): f.select_option(str(v))
        elif 'checkbox' in t: f.evaluate('(e,v)=>{if(e.checked!==v)e.click()}',v)
        else: f.fill(v); f.dispatch_event('change')
    setv('Squelch  (menu 1)',5); setv('Dual watch  (menu 17)',1); setv('Contrast  (menu 39)',12); setv('Light goes off after  (menu 26)',6); setv('Receive lamp  (menu 28)',False); setv('Menu closes after  (menu 30)',4); setv('Automatic repeater shift (VFO, US bands)  (menu 10)',False); setv('Battery saver  (menu 31)',True); setv('Line 1','TEST'); setv('Startup beep',False); setv('Start picture',3); setv('VOX  (menu 22)',0); setv('Zone  (menu 15)',1); setv('Timer while receiving and transmitting  (menu 44)',False)
    pg.click('nav >> text=Buttons'); pg.locator('fieldset select').nth(6).select_option('21')
    pg.click('nav >> text=Zones'); i=pg.locator('fieldset input').nth(1); i.fill('4-6, 9'); i.dispatch_event('change')
    pg.click('nav >> text=FM memory'); pg.click('text=New station'); q=pg.locator('aside input'); q.nth(0).fill('WKIT'); q.nth(0).dispatch_event('change'); q.nth(1).fill('101.1'); q.nth(1).dispatch_event('change')
    print(pg.evaluate("[getCh(3).lists,getCh(8).lists,getCh(2).lists,getCh(1).lists]")); want=bytes(pg.evaluate("Array.from(img)"))
    r=bytes(pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()")); print('file holds all:',r[:0x2000]==want)
    pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); print(fin()); print('page errors',errs)
S.kill(); L.wait(); a=rd('after.bin'); b0=rd('before.bin'); print('radio = edited:',a[:0x2000]==want); print('changed:',' '.join('%04x:%02x>%02x'%(k,b0[k],a[k]) for k in range(0x2000) if a[k]!=b0[k])); print(open('emu.log').read()[-300:])
