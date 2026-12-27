# Installing firmware on a UV60D in its update mode, and what the program does with KITSUNE's extras. uv60d_fw.py radio.img
import subprocess,os,sys,time,shutil
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__)); C=os.path.dirname(H); IMG=os.path.abspath(sys.argv[1]); T='/tmp/t61'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); os.chdir(T); rd=lambda f:open(f,'rb').read()
K=bytearray(rd(IMG)); K[0x1ff8:0x2000]=b'KITSUNE1'; open('kit.img','wb').write(K)
def go(env,plain):
    for f in ('n','o','o.log'):
        if os.path.exists(f): os.remove(f)
    L=subprocess.Popen([sys.executable,H+'/loader_uv60d.py','o','n'],env={**os.environ,**env})
    while not os.path.exists('n') or not rd('n'): time.sleep(.1)
    S=subprocess.Popen(['perl',C+'/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':open('n').read(),'KITSUNE_STORE':T+'/store'},stdout=subprocess.PIPE,text=True); url=S.stdout.readline().strip()
    with sync_playwright() as P:
        b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1240,'height':760}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(url); pg.select_option('#radio','uv60d')
        with pg.expect_file_chooser() as f: pg.click('header >> text=Open…')
        f.value.set_files('kit.img'); pg.wait_for_selector('tbody tr')
        if not env:
            print('set = get changes',pg.evaluate("()=>{const s=img.slice();const L=all(R.nch,hasCh);for(const i of L)setCh(i,getCh(i));const d=[];img.forEach((x,i)=>{if(x!==s[i])d.push(i.toString(16)+':'+s[i]+'>'+x)});return d}"))
            print(pg.evaluate("()=>{const o=[],f=i=>{const c=getCh(i);return[c.name,c.tx/1e5,c.perm,img[16*i+11]&15,img[16*i+12].toString(16)].join(' ')};o.push(f(172));let c=getCh(172);c.perm=0;setCh(172,c);o.push(f(172));c=getCh(172);c.perm=1;setCh(172,c);o.push(f(172));c=getCh(0);c.lists=5;c.scan=true;setCh(0,c);o.push(f(0)+' lists '+getCh(0).lists+' '+img[0xd60].toString(16));o.push(f(16));return o}"))
        pg.click('nav >> text=Firmware'); pg.screenshot(path='fw.png'); t=time.time(); pg.click('button:has-text("Install KITSUNE")'); pg.click('text=The radio doesn’t start…'); pg.click('dialog >> text=/^It is /'); pg.click('dialog >> text=Continue')
        pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/',timeout=100000); print(env,'%.0fs'%(time.time()-t),pg.inner_text('#dlg')[:200].replace('\n',' | '),errs)
    S.kill(); L.kill(); e=rd('o') if os.path.exists('o') else b''; print('  image right:',e[:len(plain)]==plain and not any(e[len(plain):]),'|',open('o.log').read().replace('\n',' '))
go({},rd(sys.argv[2])); go({'DROP':'9'},rd(sys.argv[2])); go({'V':'7.00.07'},rd(sys.argv[2]))
