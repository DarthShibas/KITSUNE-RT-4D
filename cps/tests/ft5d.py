# The FT5D in the program: files, every setting, banks, channels, and its SD card, with faults. ft5d.py BACKUP.dat [another file ...]   (made.py ft5d BACKUP.dat)
import atexit, os, re, shutil, subprocess, sys
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); FILES = [os.path.abspath(x) for x in sys.argv[1:]]; T = '/tmp/tft5d'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T + '/cards'); os.chdir(T); bad = 0
rd = lambda f: open(f, 'rb').read(); N = 130496; a = rd(FILES[0]); total = lambda d: sum(d[:N - 4]).to_bytes(4, 'big')
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else x, flush=True)
def card(n, d): os.makedirs(f'cards/{n}/FT5D/BACKUP'); open(f'cards/{n}/FT5D/BACKUP/BACKUP.dat', 'wb').write(d); return f'{T}/cards/{n}/FT5D/BACKUP/BACKUP.dat'
seal = lambda d: bytes(d[:N - 4]) + total(d); other = bytearray(a); other[0x220:0x225] = b'AH72M'; hurt = bytearray(a); hurt[0x3000] ^= 1
CARD = {k: card(k, d) for k, d in [('GOOD CARD', a), ('RELATIVE', seal(other)), ('HURT', bytes(hurt)), ('SHORT', a[:1000])]}; os.makedirs('cards/EMPTY/DCIM')
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '/dev/null', 'KITSUNE_CARDS': T + '/cards', 'KITSUNE_STORE': T + '/store', 'KITSUNE_UPDATES': T + '/upd', 'KITSUNE_FROM': 'http://127.0.0.1:9/'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
atexit.register(S.kill)
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1300, 'height': 860}); pg.set_default_timeout(15000); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'ft5d')
    img = lambda: bytes(pg.evaluate('Array.from(img)')); built = lambda: bytes(pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()")); tab = lambda t: pg.click(f'nav >> text="{t}"'); js = pg.evaluate
    def fin(): pg.wait_for_selector('dialog >> text=/^(Done|OK)$/', timeout=60000); r = pg.inner_text('#dlg'); pg.click('dialog button.go'); return r
    def openf(f):
        js('dirty=false')
        with pg.expect_file_chooser() as c: pg.click('header >> text=Open…')
        c.value.set_files(f); pg.wait_for_timeout(700)
    def use(what, k): js('dirty=false'); pg.click('header >> text=' + what); pg.locator('#dx select').select_option(CARD[k]); pg.click('dialog >> text=Continue')
    ok('the buttons speak of the card', pg.inner_text('#bread') == 'Read SD card' and pg.inner_text('#bwrite') == 'Write SD card')
    for f in FILES:
        tab('Channels'); openf(f); ok('opens ' + str(len(rd(f))) + ' bytes', js('!!img')); print('    ', js('R.summary()')); w = img()
        d = js("()=>{const s=img.slice();for(const i of all(900,hasCh)){const c=getCh(i);setCh(i,c)}const d=[];img.forEach((x,i)=>{if(x!==s[i])d.push(i.toString(16)+':'+s[i]+'>'+x)});img.set(s);return d}"); ok('set what get gave changes nothing', not d, d[:12])
        d = js("()=>{const s=img.slice(),r=[];for(const i of all(900,hasCh)){const c=getCh(i);R.delCh(i);setCh(i,c);const g=getCh(i);for(const k in c)if(c[k]!==g[k]&&!(k==='tx'&&c.perm))r.push([i,k,c[k],g[k]])}img.set(s);return r}"); ok('a channel made anew from what get gave is the same', not d, d[:8])
        ok('a file is the same again, checksum included', built() == seal(w)); d = js("all(900,hasCh).filter(i=>typeof R.fit(getCh(i))==='string').map(i=>[i,R.fit(getCh(i))])"); ok('every channel fits', not d, d[:5])
        for t in ('Settings', 'APRS', 'WIRES-X', 'Banks', 'Home', 'VFO', 'Limits', 'Skip'): tab(t); u = pg.locator('option', has_text='as on the radio (').all_inner_texts(); ok(f'{t}: every value is known', not u, u); pg.screenshot(path=f'{t}.png')
        n = js("(async()=>{const F=new Uint8Array(await new Blob(R.build(img)).arrayBuffer());return RADIOS.filter(r=>r!==R&&(r.parse(new Uint8Array(img))||r.parse(F))).map(r=>r.id)})()"); ok('no other radio takes the file', n == [], n)
    openf(FILES[0]); a0 = img()
    # every control: a change, only a few bytes, and none twice
    for t in ('Settings', 'APRS', 'WIRES-X', 'Banks'):
        js("s=>img.set(s)", list(a0)); tab(t); r = js("""a=>{const Q='.page input, .page select',L=[...document.querySelectorAll(Q)].map(e=>e.getAttribute('aria-label')||e.labels[0]?.textContent),out=[];
          for(let i=0;i<L.length;i++){img.set(a);draw();const e=[...document.querySelectorAll(Q)][i],n=L[i];
           const T=e.tagName==='SELECT'?[...e.options].map(o=>o.value).filter(v=>v!==e.value).slice(-1):e.type==='checkbox'?[!e.checked]:/number$/.test(n)?['12345']:/^Path/.test(n)?['WIDE3-3']:/^Channels/.test(n)?['4-5']:/^DTMF/.test(n)?['159D']:/^Type/.test(n)?[String(+e.value+1),String(+e.value-1)]:['NEW1'];
           const d=()=>{const r=[];img.forEach((x,k)=>{if(x!==a[k])r.push(k)});return r};let D=[];for(const v of T){if(e.type==='checkbox')e.checked=v;else e.value=v;e.onchange({target:e});D=d();if(D.length)break}out.push([n,D,D.map(k=>img[k])])}img.set(a);draw();return out}""", list(a0))
        L = [x[0] for x in r]; ok(f'{t}: {len(r)} settings, each with its own name', len(set(L)) == len(L) and all(L), [x for x in L if L.count(x) > 1]); ok(f'{t}: each changes something', all(x[1] for x in r), [x[0] for x in r if not x[1]]); ok(f'{t}: and only a little', all(len(x[1]) <= 60 for x in r), [(x[0], len(x[1])) for x in r if len(x[1]) > 60])
        # what a page changes has to reach the card: a write starts from the card's own file
        z = js("""([a,r])=>{const lost=[];for(const[n,D,V]of r){img.set(a);D.forEach((k,i)=>img[k]=V[i]);const p=R.plan(a.slice?new Uint8Array(a):a);if(!p.length){lost.push(n)}}img.set(a);return lost}""", [list(a0), r]) if t != 'Banks' else []; ok(f'{t}: each gets to the card', not z, z)
    # channels
    js("()=>{setCh(20,{...newCh(),name:'Odd split',rx:46256250,tx:46756250,rxt:'D023N',txt:'100.0'});setCh(21,{...newCh(),name:'DN',rx:44610000,tx:44110000,mode:'C4FM'});setCh(22,{...newCh(),name:'AIR',rx:11800833,tx:11800833,mode:'AM',perm:1});setCh(23,{...newCh(),name:'FAR',rx:14520000,tx:44600000,txt:'D754I',mid:true,high:false,scan:false});touch();draw()}"); w = img(); r = lambda i: w[0x2d40 + 32 * i:0x2d60 + 32 * i]
    ok('half kHz, own tones', r(20)[1] & 0x3f == 0x24 and r(20)[2:5].hex() == '462562' and r(20)[5] == 0xca and r(20)[24:27].hex() == '005000', r(20).hex()); ok('C4FM', r(21)[5] == 0xe0 and r(21)[1] == 0x10 and r(21)[31] & 8 == 0, r(21).hex()); ok('8.33 kHz in the air band', r(22)[1] == 0x42 and r(22)[2:5].hex() == '118008', r(22).hex()); ok('a split, DCS inverted, medium power, not scanned', r(23)[1] >> 4 == 3 and r(23)[24:27].hex() == '446000' and r(23)[5] == 0x89 and r(23)[29] >> 5 == 3 and w[0x2817] == 7, r(23).hex())
    g = js("[20,21,22,23].map(getCh).map(c=>[c.rx,c.tx,c.mode,c.txt,c.rxt])"); ok('and read back', g == [[46256250, 46756250, 'FM', '100.0', 'D023N'], [44610000, 44110000, 'C4FM', '', ''], [11800833, 11800833, 'AM', '', ''], [14520000, 44600000, 'FM', 'D754I', '']], g)
    # banks follow the channels
    js("s=>{img.set(s);draw()}", list(a0)); bank = lambda b: [int.from_bytes(img()[0x1540 + 200 * b + 2 * k:][:2], 'big') for k in range(100)]; B0 = bank(0); own = [v for v in B0 if v < 900]; x = own[0]; y = next(i for i in range(900) if i not in own)
    js("([x,y])=>{R.swapCh(x,y)}", [x, y]); ok('a moved channel stays in its bank', bank(0) == [y if v == x else v for v in B0], bank(0)[:6]); js("y=>R.delCh(y)", y); B = [v for v in B0 if v != x]; ok('a deleted one leaves it, the weather channels stay', bank(0) == B + [65535] * (100 - len(B)), bank(0)[:6])
    js("s=>{img.set(s);touch();draw()}", list(a0)); tab('Limits'); pg.click('text=New pair'); ok('scan limits', img()[0x2be8:0x2bea] == b'\3\3' and img()[0xaa40 + 2:][:3].hex() == '144000' and pg.locator('tbody tr').count() >= 2); tab('Skip'); pg.click('text=New frequency'); ok('a frequency to leave out', 3 in img()[0x2b84:0x2be8])
    tab('Settings'); pg.get_by_label('VFO scan covers, side A').select_option('4' if img()[0x690] != 4 else '3'); w = img(); ok('a state block and its copy keep their sums', w[0x640:0x6c0] == w[0x6c0:0x740] and w[0x6bf] == sum(w[0x640:0x6bf]) & 255)
    # the card
    js('dirty=false'); pg.click('header >> text=Read SD card'); pg.wait_for_selector('#dx select'); o = pg.locator('#dx option').all_inner_texts(); ok('lists the cards by name', o == sorted(CARD), o); pg.click('dialog >> text=Cancel')
    use('Read SD card', 'GOOD CARD'); pg.wait_for_selector('#dlg', state='hidden'); ok('reads the card', img() == a and js('fname').startswith('FT5D 2') and js('fname').endswith('.dat'), js('fname'))
    for k, t in [('RELATIVE', 'another Yaesu'), ('HURT', 'checksum'), ('SHORT', '1,000 bytes')]: use('Write SD card', k); m = fin(); ok(f'{k}: left alone', t in m, m)
    ok('and not changed', rd(CARD['RELATIVE']) == seal(other) and rd(CARD['HURT']) == bytes(hurt))
    tab('Settings'); pg.get_by_label('Time limit').select_option('4'); js("()=>{const c=newCh();c.name='WRITTEN';setCh(50,c);R.picker('').done([50]);touch();draw()}"); live = bytearray(a); live[0xcf30] ^= 5; live[0xfeca:0xfed0] = b'NEWLOG'; live = seal(live); open(CARD['GOOD CARD'], 'wb').write(live)	# meanwhile the radio changed things the program doesn't know
    use('Write SD card', 'GOOD CARD'); m = fin(); g = rd(CARD['GOOD CARD']); ok('written and read back', 'without a difference' in m and 'Read from SD' in m, m); df = [i for i in range(N - 4) if g[i] != live[i]]; ok('only what was edited differs from the newer backup', df and all(i == 0x4da or i == 0x2832 or 0x2d40 + 1600 <= i < 0x2d60 + 1600 for i in df), [hex(i) for i in df][:9]); ok('the checksum is right', g == seal(g))
    st = os.listdir('store'); ok('the card is backed up before', any(rd('store/' + f) == live and f.endswith('.dat') for f in st), st); use('Write SD card', 'GOOD CARD'); m = fin(); ok('a second time there is nothing to write', 'Nothing to write' in m, m)
    ok('the list of backups finds it', js("(async()=>(await(await api('/backups')).text()).includes('FT5D before write'))()")); p = js("(async()=>{const r=[];for(const n of['/etc/passwd','../x',''])r.push((await fetch('/card?name='+encodeURIComponent(n)+'&k='+KEY,{method:'POST'})).status);return r})()"); ok('no other file can be asked for', p == [409] * 3, p)
    # by hand, when macOS keeps the card away
    js("()=>{const c=getCh(50);c.name='BY HAND';setCh(50,c);touch();draw();dirty=false}"); pg.click('header >> text=Write SD card')
    with pg.expect_file_chooser() as c: pg.click('dialog >> text=Choose the file…')
    with pg.expect_download() as dl: c.value.set_files(CARD['GOOD CARD'])
    m = fin(); d = rd(dl.value.path()); ok('by hand: BACKUP.dat to put on the card', dl.value.suggested_filename == 'BACKUP.dat' and 'in place of the one there' in m and d == seal(d) and d[0x2d48 + 1600:][:7] == b'BY HAND', m)
    # a list started empty isn't a backup, and leaves the settings on the card alone
    js("()=>{empty();setCh(4,{...newCh(),name:'ONE'});touch();draw()}"); f = built(); ok('an empty list is no backup', len(f) != N and js('R.ext') == '.channels'); g = rd(CARD['GOOD CARD']); use('Write SD card', 'GOOD CARD'); m = fin(); e = rd(CARD['GOOD CARD']); K = [i for i in range(N - 4) if e[i] != g[i] and not (0x1540 <= i < 0x9dc0 or 0x540 <= i < 0x5b8)]; ok('the settings stay with a new list', 'without a difference' in m and not K and e[0x2800:0x2b84].count(3) == 1, (m, K[:9])); ok('no backup is named .channels', all(f.endswith('.dat') for f in os.listdir('store')))
    shutil.rmtree('cards'); os.makedirs('cards'); js('dirty=false'); pg.click('header >> text=Read SD card'); pg.wait_for_selector('dialog >> text=Refresh'); ok('no card: says what to do', 'Write to SD' in pg.inner_text('#dlg') and 'No SD card' in pg.inner_text('#dlg')); pg.click('dialog >> text=Cancel')
    ok('no errors on the page', not errs, errs); b.close()
print('failed:', bad); sys.exit(bad > 0)
