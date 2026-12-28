# Startup beep, key beep and voice prompts: the same three lines on every radio, and what each writes. sounds.py; no radio and no files
import os, subprocess, sys
from playwright.sync_api import sync_playwright
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x), flush=True)
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_UPDATES': '/tmp/ksn'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
# marks that make an empty image one with settings, and where the switches are: address, bit, value of the byte when on
READY = {'ft5d': "()=>{img.fill(0,0x490,0x500);draw()}", 'rt752': "()=>{img.fill(0,33120,33120+152);wr32(33120,0x4d4b3739);img[33120+41]=7;draw()}", 'uv60d': "()=>{img.fill(0,0x1be0,0x1be0+15);img[0x1be0+15]=76;[...'KITSUNE1'].forEach((c,k)=>img[0x1ff8+k]=c.charCodeAt(0));img[0xe90]&=254;draw()}", 'rt900bt': "()=>{img.fill(0,0x9000,0x9040);draw()}", 'uv9px': "()=>{img.fill(0,0x880,0x8c0);draw()}", 'tdm8s': "()=>{img.fill(0,0x2b0,0x2c8);draw()}", 'qrz1': "()=>{img.fill(0,0x1140,0x1180);draw()}", 'uv980p': "()=>{img.fill(0,0x8a0,0x900);draw()}", 'uv5rx3': "()=>{img.fill(0,0xe28,0xe58);draw()}", 'uv13pro': "()=>{for(let a=0x8000;a<img.length;a++)if(img[a]===255)img[a]=0;draw()}",
         'rt890': "()=>{for(let a=0x20;a<0x60;a++)img[a]=0;img[0x33]=6;draw()}", 'rt4d': "()=>{const d=new Uint8Array(0x43500+1024+1024).fill(255);d.set(img);[...'KSET'].forEach((c,i)=>d[0x43500+i]=c.charCodeAt(0));d[0x43505]=1;d.set([42,0,1,0],0x43508);window.D4=d;draw()}"}
HAS = {'rt890': (1, 1, 1), 'uv13pro': (0, 1, 1), 'uv5rx3': (0, 1, 1), 'rt900bt': (0, 1, 1), 'uv9px': (0, 1, 1), 'uv980p': (0, 1, 1), 'tdm8s': (0, 1, 1), 'qrz1': (0, 1, 0), 'rt752': (1, 1, 0), 'uv60d': (1, 1, 0), 'rt4d': (0, 0, 0), 'ft5d': (0, 1, 0)}; NAMES = ['Startup beep', 'Key beep', 'Voice prompts']
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 1000}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.wait_for_timeout(500)
    row = lambda n: pg.evaluate("n=>{const h=[...document.querySelectorAll('.page h2')].find(x=>x.textContent==='Sounds'),l=[...h.nextElementSibling.querySelectorAll('label')].find(x=>x.textContent.startsWith(n)),e=document.getElementById(l.htmlFor);return[e.tagName,e.type||'',e.checked??e.value??'',e.textContent.slice(0,60),l.textContent]}", n)
    def click(n): pg.evaluate("n=>{const h=[...document.querySelectorAll('.page h2')].find(x=>x.textContent==='Sounds'),l=[...h.nextElementSibling.querySelectorAll('label')].find(x=>x.textContent.startsWith(n));document.getElementById(l.htmlFor).click()}", n)
    for r in HAS:
        pg.evaluate("()=>{dirty=false;for(const r of RADIOS)if(r.doc)r.doc.dirty=false}"); pg.select_option('#radio', r); pg.evaluate("()=>{empty();draw()}")
        if r in READY and r != 'rt4d': pg.evaluate(READY[r])
        pg.click('nav >> text=Settings')
        if r == 'rt4d':  # its settings need an image of the full length: made by the page itself from a longer one
            pg.evaluate("()=>{const n=0x43500+1024+4096;for(let L=0x43500;L<=n;L+=1024){const d=new Uint8Array(L).fill(255);d.set(img.subarray(0,Math.min(img.length,L)));for(const at of[0x43500,0x43100,0x43900])if(at+12<=L){[...'KSET'].forEach((c,i)=>d[at+i]=c.charCodeAt(0));d[at+5]=1;d.set([42,0,1,0],at+8)}const k=img;img=d;draw();if([...document.querySelectorAll('.page h2')].some(x=>x.textContent==='Sounds'))return;img=k}draw()}")
        if not pg.locator('.page h2 >> text=/^Sounds$/').count(): ok(f'{r}: has the group', False, pg.inner_text('.page')[:200]); continue
        L = pg.evaluate("()=>[...[...document.querySelectorAll('.page h2')].find(x=>x.textContent==='Sounds').nextElementSibling.querySelectorAll('label')].map(x=>x.textContent.replace(/ +\\(menu.*/,''))"); ok(f'{r}: the three lines, in order', L[:3] == NAMES, L)
        for n, h in zip(NAMES, HAS[r]):
            e = row(n)
            if not h: ok(f'   {n}: says why there is no switch', e[0] == 'SPAN' and len(e[3]) > 10, e); print('        ', e[3]); continue
            if e[0] == 'SELECT': ok(f'   {n}: a choice with Off', 'Off' in e[3], e); continue
            old = pg.evaluate("()=>[...img]"); click(n); new = pg.evaluate("()=>[...img]"); f = row(n); d = [(hex(i), x, y) for i, (x, y) in enumerate(zip(old, new)) if x != y]; click(n)
            ok(f'   {e[4]}: switches, {d}', e[2] != f[2] and len(d) <= 2 and row(n)[2] == e[2], (e, f, d))
        pg.screenshot(path=f'/tmp/sounds-{r}.png')
    # UV60D: a start picture stays when the beep is switched
    pg.evaluate("()=>{dirty=false}"); pg.select_option('#radio', 'uv60d'); pg.evaluate(READY['uv60d']); R = {}
    for v in range(5): pg.evaluate("v=>{img[0xe97]=v;img[0x1bee]&=63;draw()}", v); on = row(NAMES[0])[2]; click(NAMES[0]); R[v] = [on, *pg.evaluate("()=>[img[0xe97],img[0x1bee]>>6]")]
    ok('uv60d: beep and picture', R == {0: [True, 0, 2], 1: [True, 4, 2], 2: [False, 2, 1], 3: [False, 3, 1], 4: [False, 4, 1]}, R)
    # RT-752: the lamp and the beep share a byte
    pg.evaluate("()=>{dirty=false;for(const r of RADIOS)if(r.doc)r.doc.dirty=false}"); pg.select_option('#radio', 'rt752'); pg.evaluate(READY['rt752']); click(NAMES[0]); v1 = pg.evaluate("()=>img[33120+125]"); pg.evaluate("()=>{[...document.querySelectorAll('.page label')].filter(l=>l.textContent.startsWith('Scan lamp')).forEach(l=>document.getElementById(l.htmlFor).click())}"); v2 = pg.evaluate("()=>img[33120+125]"); click(NAMES[0]); v3 = pg.evaluate("()=>img[33120+125]"); ok('rt752: lamp and beep apart', (v1, v2, v3) == (2, 3, 1), (v1, v2, v3))
    pg.evaluate("()=>{img[33120+41]=6;draw()}"); e = row(NAMES[0]); ok('rt752 before v2.2: says where it is', e[0] == 'SPAN' and 'Goes with the key beep' in e[3], e)
    ok('no page errors', not errs, errs); b.close()
S.kill(); print('failed:', bad); sys.exit(bad > 0)
