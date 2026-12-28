# The page itself, on every radio, with made-up channels: every page opens, channels are marked, moved, deleted and undone, a file and a CSV
# give back what was saved, and files that belong to no radio, or to another one, are refused. The TD-M8S has no names, 22 slots and one band: there
# the frequencies are others and tell the channels apart. page.py; needs no radio and no files
import os, subprocess, sys
from playwright.sync_api import sync_playwright
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x), flush=True)
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_UPDATES': '/tmp/kpage'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
# The FT5D has one DCS code for both directions, and no receive only
MADE = """()=>{for(const r of RADIOS)r.doc=null;empty();const F=[[14652000,14652000,{}],[14694000,14634000,{txt:'100.0'}],[44600000,44600000,{narrow:true,rxt:R.id==='ft5d'?'D754N':'D023N',txt:'D754I'}],[46255000,46755000,{high:false,mid:true,txt:'141.3'}],
 [16255000,0,{perm:1,scan:false}],[44927500,44427500,{high:false}],[14600000,14600000,{}],[14610000,14610000,{}],[14620000,14620000,{}],[14630000,14630000,{}]];
 if(!R.nameLen){F.length=0;for(let i=0;i<10;i++)F.push([44600000+i*10000,44600000+i*10000,[{},{txt:'100.0'},{narrow:true,rxt:'D023N',txt:'D754I'},{high:false},{perm:1,scan:false,tx:0}][i]||{}])}
 F.forEach(([rx,tx,o],i)=>setCh(i,{...newCh(),name:'Test '+(i+1),rx,tx,...o}));if(R.setWord&&R.id!=='rt890')R.picker('Local').done([]);draw()}"""
FILE = "(async()=>new Uint8Array(await new Blob(R.build(img)).arrayBuffer()))()"
try:
    with sync_playwright() as P:
        b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); p = b.new_page(viewport={'width': 1300, 'height': 800}); errs = []; p.on('pageerror', lambda e: errs.append(str(e))); p.goto(url); p.wait_for_selector('.empty')
        n = lambda *l: p.evaluate('l=>l.map(i=>hasCh(i)?R.nameLen?getCh(i).name.replace(/test /i,""):(getCh(i).rx-44600000)/10000+1:"-").join(" ")', list(l)); row = lambda i: p.locator(f'tr[data-i="{i}"]')
        for r in p.evaluate('RADIOS.map(r=>r.id)'):
            print(r); p.select_option('#radio', r); p.evaluate(MADE); T = p.evaluate('TABS()'); shown = []
            for t in T: p.click(f'nav >> text="{t}"'); shown.append(len(p.inner_text('#main')) > 40)
            ok(f'  {len(T)} pages', all(shown), dict(zip(T, shown))); p.click('nav >> text=Channels'); p.evaluate('()=>{hist=[];prev=snap();window.B=img.slice()}'); first = '1 2 3 4 5 6 7 8'
            row(1).click(); row(3).click(modifiers=['Shift']); ok('  three marked', p.inner_text('aside h2') == '3 channels marked')
            row(1).drag_to(row(6), target_position={'x': 200, 'y': 25}); ok('  dragged below 7', n(*range(8)) == '1 5 6 7 2 3 4 8', n(*range(8)))
            p.click('text=Move up'); ok('  moved up', n(*range(8)) == '1 5 6 2 3 4 7 8', n(*range(8)))
            row(0).click(); p.click('aside >> text=Move to slot…'); far = p.evaluate('Math.min(100,R.nch-1)'); p.fill('dialog input', str(far + 1)); p.click('dialog button.go'); ok('  to an empty slot nothing else moves', n(0, 1, far) == '- 5 1', n(0, 1, far))
            row(4).click(); row(6).click(modifiers=['Shift']); p.click('aside >> text=/^Delete/'); p.click('dialog button.del'); ok('  deleted', n(4, 5, 6) == '- - -', n(4, 5, 6))
            for _ in range(4): p.click('.bar >> text=Undo')
            ok('  undone', p.evaluate('img.every((x,i)=>x===B[i])') and n(*range(8)) == first)
            G = p.evaluate("""async()=>{const f=await FILE,q=R.parse(f),a=all(R.nch,hasCh).map(getCh),im=img;img=q.img;const c=all(R.nch,hasCh).map(getCh);img=im;
              const F=['name','rx','tx','mode','narrow','rxt','txt','high','mid','scan','perm'],L=await new Promise(r=>{const s=URL.createObjectURL;URL.createObjectURL=x=>{x.text().then(r);URL.createObjectURL=s;return s.call(URL,x)};exportCsv()}),
              Q=parseCsv(L),H=Q[0].map(x=>x.trim().toLowerCase()),D=Q.slice(1).map(r=>csvChannel(k=>{const i=H.indexOf(k);return i<0?'':r[i].trim()},false));
              const eq=(x,y,G)=>x.length===y.length&&x.every((u,i)=>G.every(k=>u[k]===y[i][k]||k==='tx'&&u.perm===1));
              return[eq(a,c,F),eq(a,D,F),RADIOS.filter(r=>r!==R&&r.parse(f)).map(r=>r.id).join(),[0,255].map(v=>!!R.parse(new Uint8Array(f.length).fill(v))&&v===0).join()]}""".replace('FILE', FILE))
            ok('  a file gives everything back', G[0]); ok('  a CSV gives everything back', G[1]); ok('  no other radio takes the file', G[2] == '', G[2])
            if r != 'rt4d': ok('  a file of zeros is refused', G[3] == 'false,false', G[3])	# .4rdmf has nothing to know it by
            p.evaluate('dirty=false')
        a = p.locator('header a'); ok('Buy me a Coffee: the owner’s page, in a tab of its own', a.count() == 1 and a.get_attribute('href') == 'https://buymeacoffee.com/hYv08Ux8lV' and a.get_attribute('target') == '_blank' and 'noopener' in a.get_attribute('rel'))
        ok('no errors on the page', not errs, errs); b.close()
finally: S.kill()
sys.exit(bad > 0)
