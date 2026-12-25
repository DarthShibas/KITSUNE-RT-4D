import subprocess,os,json,re
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['perl','res/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':''},stdout=subprocess.PIPE,text=True); url=s.stdout.readline().strip()
E='/home/claude/emu/'
def inject(route):
    r=route.fetch(); t=r.text()
    a,b=t.split("addRadio({id:'rt4d'") ; 
    assert "addRadio({id:'rt890'" in a+b
    t=t.replace("addRadio({id:'rt4d'","window.T4={SIZE,hasZn,getZn,setZn,NZN,hasCt,getCt,setCt,NCT,hasGl,getGl,setGl,NGL};addRadio({id:'rt4d'",1)
    route.fulfill(response=r,body=t)
with sync_playwright() as P:
    b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1240,'height':760}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:print('  log',m.text[:300]))
    pg.route(lambda u:u.split('?')[0].endswith('/') ,inject)
    pg.goto(url); pg.screenshot(path='u0.png')
    def openf(p,wait='tbody tr'):
        with pg.expect_file_chooser() as f: pg.click('header >> text=Open…')
        f.value.set_files(p); pg.wait_for_selector(wait)
    openf('../emu/user.4rdmf')
    print('4D reencode diffs',pg.evaluate("""()=>{const {SIZE,hasZn,getZn,setZn,NZN,hasCt,getCt,setCt,NCT,hasGl,getGl,setGl,NGL}=T4,a=img.slice();for(const i of all(R.nch,hasCh))setCh(i,getCh(i));for(const i of all(NZN,hasZn))setZn(i,getZn(i));for(const i of all(NCT,hasCt))setCt(i,getCt(i));for(const i of all(NGL,hasGl))setGl(i,getGl(i));return a.filter((x,i)=>x!==img[i]).length}"""), pg.inner_text('.bar span'))
    with pg.expect_download() as d: pg.click('text=Export CSV')
    d.value.save_as('/tmp/e4.csv')
    RT="""csv=>{const Q=parseCsv(csv),H=Q[0].map(x=>x.trim().toLowerCase());let bad=0,n=0;for(const r of Q.slice(1)){const c=csvChannel(k=>{const i=H.indexOf(k);return i<0||r[i]==null?'':r[i].trim()},false);n++;const a=getCh(+r[0]-1);const F=['name','rx','tx','mode','narrow','rxt','txt','high','scan','perm'].concat(R.id==='rt4d'?['cc','ts','contact','group']:[]);const df=F.filter(k=>c[k]!==a[k]&&!(k==='tx'&&a.perm===1));if(df.length&&bad++<4)console.log(df.join(),JSON.stringify(c),JSON.stringify(a))}return[n,bad]}"""
    print('4D csv round trip',pg.evaluate(RT,open('/tmp/e4.csv',encoding='utf-8').read()))
    for t in ['Zones','Contacts','RX groups','DMR ID','Firmware','Help','Channels']: pg.click(f'nav >> text={t}')
    pg.click('tbody tr:nth-child(3)'); pg.screenshot(path='u1.png')
    pg.select_option('#radio','rt890'); print('switched:',pg.inner_text('#main')[:120].replace('\n',' | '))
    for f in ['user1.img','user2.img','user3.updat','spi.bin']:
        if not os.path.exists(E+f): print('no',f); continue
        pg.evaluate("dirty=false"); openf(E+f); print(f,pg.inner_text('.bar span'),pg.evaluate("extra&&[extra.model,Object.keys(extra.mem_extra||{}).length]"))
        print('  reencode', pg.evaluate("""()=>{const a=img.slice(),W={};let n=0;for(const i of all(R.nch,hasCh)){const b=getCh(i);setCh(i,b);if(JSON.stringify(getCh(i))!==JSON.stringify(b)){if(n++<3)console.log('SEM',JSON.stringify(b),JSON.stringify(getCh(i)))}for(let k=0;k<32;k++){const p=0x1000+32*i+k;if(a[p]!==img[p])(W[k]=W[k]||[]).push([i,a[p],img[p]])}}const r=[n,Object.entries(W).map(([k,v])=>[k,v.length,v.slice(0,3)])];img=a;return JSON.stringify(r)}"""))
        with pg.expect_download() as d: pg.click('text=Export CSV')
        d.value.save_as('/tmp/e8.csv'); print('  csv',pg.evaluate(RT,open('/tmp/e8.csv',encoding='utf-8').read()))
        with pg.expect_download() as d: pg.click('header >> text=Save')
        d.value.save_as('/tmp/s8.img'); o=open(E+f,'rb').read(); n=open('/tmp/s8.img','rb').read(); print('  saved',d.value.suggested_filename,len(n),'identical' if n==o else 'image same' if n[:40960]==(o[:40960] if len(o)<4e6 else o[0x3c1000:0x3cb000]) else 'DIFF', n[40960:40976])
    pg.evaluate("dirty=false"); openf(E+'user2.img'); pg.click('tbody tr:nth-child(12)'); pg.screenshot(path='u2.png')
    pg.click('nav >> text=Settings'); pg.screenshot(path='u3.png')
    pg.click('nav >> text=Scan lists'); pg.click('tbody tr:nth-child(1)'); pg.screenshot(path='u4.png')
    pg.click('nav >> text=Firmware'); pg.screenshot(path='u5.png'); pg.click('nav >> text=Channels')
    before=pg.inner_text('.bar span'); pg.click('text=Copy from RT-4D…'); pg.wait_for_selector('dialog select'); print('sets',pg.eval_on_selector_all('dialog option','e=>e.map(x=>x.textContent)')[:8])
    pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=Add channels'); print(pg.inner_text('#dlg')[:600]); pg.screenshot(path='u6.png'); pg.click('dialog >> text=/^Add$/'); pg.wait_for_timeout(500); print(before,'->',pg.inner_text('.bar span'))
    pg.select_option('#radio','rt4d'); print('back on 4D',pg.inner_text('.bar span')); pg.click('text=Copy from RT-890…'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=Add channels'); print(pg.inner_text('#dlg')[:500]); pg.click('dialog >> text=/^Add$/'); pg.wait_for_timeout(500); print('->',pg.inner_text('.bar span'))
    # wrong radio's file
    pg.evaluate("dirty=false;for(const r of RADIOS)if(r.doc)r.doc.dirty=false")
    with pg.expect_file_chooser() as f: pg.click('header >> text=Open…')
    f.value.set_files(E+'user1.img'); pg.wait_for_selector('dialog >> text=/Open it for/'); print(pg.inner_text('#dlg').replace('\n',' | ')); pg.click('dialog >> text=/Open it for/'); pg.wait_for_timeout(400); print(pg.input_value('#radio'),pg.inner_text('.bar span'))
    fw={'mika':'res/firmware/MIKA_v1.2_RT-890_pcb2.0.bin','kit':'res/firmware/KITSUNE_v1.3_RT-4D.bin'}
    for r in ('rt4d','rt890'):
        for k,p in fw.items(): print(r,k,pg.evaluate("([r,a])=>RADIOS.find(x=>x.id===r).fw.check(Uint8Array.from(a))",[r,list(open(p,'rb').read())]) or 'accepted')
    pg.evaluate("dirty=false;for(const r of RADIOS)if(r.doc)r.doc.dirty=false"); print('errors',errs); pg.close(); b.close()
s.kill()
from PIL import Image
o=Image.new('RGB',(1860,1720),'gray')
for k,n in enumerate([1,2,3,4,5,6]): o.paste(Image.open(f'u{n}.png').convert('RGB').resize((925,567)),(k%2*932,k//2*573))
o.save('m.png')
