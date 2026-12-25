# The UV60D in the program: files, editing, cable. uv60d.py radio.img
import subprocess,os,sys,time,shutil,struct
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__)); C=os.path.dirname(H); IMG=os.path.abspath(sys.argv[1]); T='/tmp/t60'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); os.chdir(T)
rd=lambda f:open(f,'rb').read(); a=rd(IMG)[:0x2000]; open('e','wb').write(a)
L=subprocess.Popen([sys.executable,H+'/radio_uv60d.py','e','n'],env={**os.environ,'DROP':os.environ.get('DROP','0')})
while not os.path.exists('n') or not rd('n'): time.sleep(.1)
S=subprocess.Popen(['perl',C+'/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':open('n').read(),'KITSUNE_STORE':T+'/store'},stdout=subprocess.PIPE,text=True); url=S.stdout.readline().strip()
with sync_playwright() as P:
    b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1240,'height':760}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(url); pg.select_option('#radio','uv60d')
    def fin(ms=90000): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/',timeout=ms); r=pg.inner_text('#dlg')[:230].replace('\n',' | '); pg.click('dialog button.go'); return r
    with pg.expect_file_chooser() as f: pg.click('header >> text=Open…')
    f.value.set_files(IMG); pg.wait_for_selector('tbody tr'); print('file:',pg.inner_text('.bar span'),pg.locator('tbody tr').count(),'rows')
    print('set = get changes',pg.evaluate("()=>{const s=img.slice();const L=all(R.nch,hasCh);for(const i of L)setCh(i,getCh(i));const d=[];img.forEach((x,i)=>{if(x!==s[i])d.push(i.toString(16)+':'+s[i]+'>'+x)});img.set(s);return d}"))
    r=bytes(pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()")); print('memory kept in saved file:',r[:0x2000]==a); open('saved.img','wb').write(r)
    pg.evaluate("dirty=false"); t=time.time(); pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('#file:has-text("UV60D 2")',timeout=60000); print('read %.1fs exact:'%(time.time()-t),bytes(pg.evaluate("Array.from(img)"))==a)
    pg.evaluate("""()=>{const F=free(R.nch,hasCh);window.F=F;setCh(F,{name:'NEW ONE',rx:14658000,tx:14598000,perm:0,mode:'FM',narrow:true,rxt:'D023I',txt:'100.0',high:false,mid:true,scan:true,lists:2});const c=getCh(1);c.perm=1;setCh(1,c);R.swapCh(0,2);touch();draw()}"""); pg.wait_for_timeout(200)
    print(pg.evaluate("[F,getCh(F),getCh(1),getCh(0).name,getCh(2).name]")); pg.locator('tr[data-i="1"]').click(); pg.screenshot(path='cps.png')
    want=bytes(pg.evaluate("Array.from(img)")); r=bytes(pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()")); open('edited.img','wb').write(r)
    for _ in 'ab': pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); print(fin())
    pg.click('nav >> text=Firmware'); pg.screenshot(path='fw.png'); pg.click('text=Back up 8 KB'); pg.click('dialog >> text=Continue'); print(fin()); print('page errors',errs)
S.kill(); time.sleep(.3); L.kill(); e=rd('e.out'); print('radio holds what was edited:',e==want,' changed bytes from 1D00 on:',sum(x!=y for x,y in zip(e[0x1d00:],a[0x1d00:])),' settings changed:',sum(x!=y for x,y in zip(e[0xe28:0xf50],a[0xe28:0xf50]))); print(open('e.log').read().replace('\n',', ')[:300])
