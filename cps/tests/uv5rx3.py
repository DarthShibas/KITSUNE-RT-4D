# The UV-5RX3 in the program: files, editing, every setting, cable, faults. uv5rx3.py radio.img [another.img ...]; made.py makes one
import atexit, base64, json, os, re, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); IMGS = [os.path.abspath(x) for x in sys.argv[1:]]; T = '/tmp/t5rx3'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T)
N = 0x1948; rd = lambda f: open(f, 'rb').read(); meta = lambda b: json.loads(base64.b64decode(b[N + 13:])); a = rd(IMGS[0])[:N]; bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x)[:900], flush=True)
def radio(n, mem, **env):
    open(n, 'wb').write(mem); L = subprocess.Popen([sys.executable, H + '/radio_uv5rx3.py', n, n + '.pty'], env={**os.environ, **env})
    while not os.path.exists(n + '.pty') or not rd(n + '.pty'): time.sleep(.05)
    return L, open(n + '.pty').read()
broken = bytearray(a); broken[0x1908:0x1948] = a[0x1909:0x1948] + b'\x80'  # the limits moved by one byte, as a wrong write leaves them
R = {k: radio(k, a, **e) for k, e in {'good': {'DEAF': '1', 'DROP': '1'}, 'old': {'LONG': '1'}, 'other': {'FW': 'N5R340B'}, 'cut': {'CUT': '4', 'DROP': '1'}, 'lose': {'LOSE': '1'}, 'gone': {'SHORT': '40', 'DROP': '1'}, 'dead': {'DEAF': '999'}}.items()}
R['hurt'] = radio('hurt', bytes(broken)); KNOWN = {*range(8, 0x808), *range(0x1008, 0x1808), *range(0xb08, 0xbf8), *range(0xc88, 0xcc8), *range(0xe28, 0xe58), *range(0xf10, 0xf50), *range(0x1828, 0x1836), *range(0x1908, 0x1918)}
odd = bytes(v if i < 8 or i in KNOWN or 0x1838 <= i < 0x1848 else v ^ 0x11 for i, v in enumerate(a)); R['odd'] = radio('odd', odd)  # as another state, or an unlock, may leave what isn't known
R['tx220'] = radio('tx220', a[:0x190b] + b'\x01\x74' + a[0x190d:], DROP='1')
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': ':'.join(p for _, p in R.values()), 'KITSUNE_STORE': T + '/store', 'KITSUNE_UPDATES': T + '/upd', 'KITSUNE_FROM': 'http://127.0.0.1:9/'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
atexit.register(lambda: (S.kill(), [L.kill() for L, _ in R.values()]))
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 860}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'uv5rx3')
    img = lambda: bytes(pg.evaluate('Array.from(img)')); built = lambda: bytes(pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()")); tab = lambda t: pg.click(f'nav >> text="{t}"')
    def fin(): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=180000); r = pg.inner_text('#dlg'); pg.click('dialog button.go'); return r
    def cable(what, k): pg.evaluate('dirty=false'); pg.click('header >> text=' + what); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue')
    def openf(f):
        pg.evaluate('dirty=false')
        with pg.expect_file_chooser() as c: pg.click('header >> text=Open…')
        c.value.set_files(f); pg.wait_for_timeout(300)
    def clean(k): l = open(k + '.log').read(); return not any(x in l for x in ('bad', 'unexpected', 'speed', 'first')), l[:400]
    for f in IMGS:
        openf(f); ok('opens a file', img() == rd(f)[:N]); print('    ', pg.inner_text('.bar span'))
        d = pg.evaluate("()=>{const s=img.slice();for(const i of all(R.nch,hasCh))setCh(i,getCh(i));const d=[];img.forEach((x,i)=>{if(x!==s[i])d.push(i.toString(16)+':'+s[i]+'>'+x)});img.set(s);return d}"); ok('set what get gave changes nothing', not d, d[:12]); ok('saves the same file', built()[:N] == rd(f)[:N] and meta(built()) == meta(rd(f)), len(built()))
        d = pg.evaluate("all(R.nch,hasCh).filter(i=>typeof R.fit(getCh(i))==='string').length"); ok('every channel fits', d == 0, d); tab('Settings'); u = pg.locator('option', has_text='as on the radio (').all_inner_texts(); ok('every value is known', not u, u); tab('Channels')
        n = pg.evaluate("(async()=>{const F=new Uint8Array(await new Blob(R.build(img)).arrayBuffer());return RADIOS.filter(r=>r!==R&&(r.parse(new Uint8Array(img))||r.parse(F))).map(r=>r.id)})()"); ok('no other radio takes the file', n == [], n)
    two = bytearray(a); two[0x190b:0x190d] = b'\x01\x74'; ok('a UV-5R without 1.25 m isn’t taken', not pg.evaluate("x=>!!R.parse(new Uint8Array(x))", list(two)))
    openf(IMGS[0]); t = time.time(); cable('Read radio', 'good'); pg.wait_for_selector('#dlg', state='hidden', timeout=90000); ok('read exactly, though it loses a byte, %.1f s' % (time.time() - t), img() == a, [hex(i) for i in range(N) if img()[i] != a[i]][:9]); ok('nothing the radio doesn’t expect', *clean('good'))
    for k in ('old', 'gone'): cable('Read radio', k); pg.wait_for_selector('#dlg', state='hidden', timeout=90000); ok('read exactly: ' + k, img() == a)
    q = pg.evaluate("""()=>{const s=img.slice(),r=[];for(const t of['','67.0','100.0','254.1','D023N','D645N','D754N','D023I','D754I']){setCh(5,{...getCh(5),txt:t,rxt:''});r.push([t,getCh(5).txt,rd16(8+80+10)])}img.set(s);return r}""")
    ok('tones as CHIRP and the maker’s program number them', all(x[0] == x[1] for x in q) and [x[2] for x in q] == [0, 670, 1000, 2541, 1, 94, 105, 106, 210], q)
    q = pg.evaluate("['GMRS 15','GMRS 15R','NOAA WX7','a very long name','Test 1'].map(n=>R.fit({...newCh(),name:n}).name)"); ok('names', q == ['GMRS 15', 'GMRS15R', 'NOAAWX7', 'A VERY', 'TEST 1'], q)
    # every control: a change, and only bytes its maker's program or CHIRP writes
    tab('Settings'); L = pg.evaluate("[...document.querySelectorAll('.page input, .page select')].map(e=>e.labels[0]?.textContent)"); n = len(L); ok(f'{n} settings, each with its own name', len(set(L)) == n and all(L), L); dead, out, seen = [], [], {}
    MAP = [(0xb08, 0xf0), (0xc88, 0x40), (0xe28, 48), (0xf10, 0x40), (0x1828, 14), (0x1908, 11)]
    for i in range(n):
        pg.evaluate("s=>{img.set(s);draw()}", list(a))
        pg.evaluate("""i=>{const e=[...document.querySelectorAll('.page input, .page select')][i],n=e.labels[0].textContent;if(e.type==='checkbox'){e.click();return}
          if(e.tagName==='SELECT')e.value=[...e.options].find(o=>o.value!==e.value).value;else e.value=/tone/.test(n)?'D023N':/frequency/.test(n)?'223.5':/offset/.test(n)?'1.6':/text/.test(n)?'HI':/ID/.test(n)?'123':'12';e.onchange()}""", i)
        w = img(); d = [k for k in range(N) if w[k] != a[k]]
        if not d: dead.append(L[i])
        if any(not any(x <= k < x + y for x, y in MAP) for k in d): out.append((L[i], d))
        seen.setdefault(tuple((k, w[k] ^ a[k]) for k in d), []).append(L[i])
        want = pg.evaluate("s=>{const o=new Uint8Array(s),p=R.plan(o);return p.length===1&&p[0].good(img)}", list(a))
        if not want: out.append((L[i], 'isn’t written'))
    ok('each changes something', not dead, dead); ok('nothing else, and all of it is written', not out, out); ok('no two change the same', all(len(v) == 1 for v in seen.values()), [v for v in seen.values() if len(v) > 1])
    pg.evaluate("s=>{img.set(s);draw()}", list(a))
    pg.get_by_label('Squelch').select_option('5'); pg.get_by_label('VFO A: frequency').fill('223.5'); pg.get_by_label('VFO A: frequency').press('Tab'); pg.get_by_label('VFO B: offset, MHz').fill('5'); pg.get_by_label('VFO B: offset, MHz').press('Tab'); pg.get_by_label('Start text, line 2').fill('hello'); pg.get_by_label('Start text, line 2').press('Tab'); pg.get_by_label('Transmits above 480 MHz').check()
    w = img(); ok('as the maker’s program stores them', w[0xf10:0xf18] == bytes([2, 2, 3, 5, 0, 0, 0, 0]) and w[0xf38:0xf3e] == bytes([0, 0, 5, 0, 0, 0]) and w[0x182f:0x1836] == b'HELLO  ' and w[0xe28] == 5 and w[0x1912] == 1, (w[0xf10:0xf18], w[0xf38:0xf3e], w[0x182f:0x1836])); pg.screenshot(path='settings.png')
    pg.get_by_label('VFO A: frequency').fill('190'); pg.get_by_label('VFO A: frequency').press('Tab'); ok('a frequency it can’t do is refused', img() == w)
    pg.evaluate("()=>{const F=free(R.nch,hasCh);window.F=F;setCh(F,{name:'New rpt',rx:22408000,tx:22248000,perm:0,mode:'FM',narrow:true,rxt:'D645I',txt:'100.0',high:false,mid:false,scan:false,busy:true,pid:1,code:3});const c=getCh(1);c.perm=1;setCh(1,c);R.swapCh(0,2);R.delCh(3);touch();draw()}")
    w = img(); q = pg.evaluate("[8+16*F,0x1008+16*F]"); ok('a 1.25 m channel, byte for byte', w[q[0]:q[0] + 16] == bytes.fromhex('0080402200802422') + bytes([199, 0, 0xe8, 3, 3, 0, 1, 9]) and w[q[1]:q[1] + 7] == b'NEW RPT', w[q[0]:q[0] + 16].hex()); open('edited.img', 'wb').write(built())
    for k in ('good', 'old', 'lose'):
        t = time.time(); cable('Write radio', k); r = fin(); W = re.findall('wrote (\\w+)', open(k + '.log').read()); print('     %.1f s, %d blocks' % (time.time() - t, len(W)))
        ok('written and checked: ' + k, 'without a difference' in r, r); g = rd(k + '.out'); ok('the radio holds what was edited, the rest untouched: ' + k, g == w, [hex(i) for i in range(N) if g[i] != w[i]]); ok('nothing the radio doesn’t expect: ' + k, *clean(k)); ok('in the upper block only text and limits: ' + k, {x for x in W if int(x, 16) >= 0x1800} == {'1ee0', '1fc0'}, W)
        cable('Write radio', k); r = fin(); ok('a second time there is nothing to write', 'Nothing to write' in r, r)
    cable('Write radio', 'odd'); r = fin(); g = rd('odd.out'); ok('what isn’t known stays as the radio has it', 'without a difference' in r and all(g[i] == odd[i] for i in range(N) if i not in KNOWN) and g[8:0x808] == w[8:0x808], r)
    cable('Write radio', 'other'); r = fin(); ok('a radio with other firmware is left alone', 'N5R340B' in r and not os.path.exists('other.out'), r)
    cable('Write radio', 'cut'); r = fin(); ok('a write that breaks off is said', 'didn’t confirm' in r, r); cable('Write radio', 'cut'); r = fin(); ok('and repeated', 'without a difference' in r and rd('cut.out') == w, r)
    cable('Read radio', 'dead'); r = fin(); ok('no answer', 'No answer' in r, r); ok('backups of what was there', any(rd('store/' + f)[:N] == a for f in os.listdir('store')))
    # 1.25 m comes back
    cable('Read radio', 'tx220'); pg.wait_for_selector('#dlg', state='hidden', timeout=90000); tab('Channels'); pg.evaluate("()=>{setCh(100,{...newCh(),name:'X',rx:22350000,tx:22350000});draw();pick(100)}"); ok('says that 1.25 m is outside the limits', 'won’t transmit here' in pg.inner_text('aside'), pg.inner_text('aside')); tab('Settings'); pg.get_by_label('2 m and 1.25 m', exact=True).select_option('136-260'); cable('Write radio', 'tx220'); r = fin(); ok('and brings it back', 'without a difference' in r and rd('tx220.out')[0x1908:0x1913] == a[0x1908:0x1913], r)
    open('broken.img', 'wb').write(bytes(broken) + rd(IMGS[0])[N:]); openf('broken.img'); tab('Settings'); ok('damaged limits in a file are said', 'damaged' in pg.inner_text('.page')); cable('Write radio', 'old'); r = fin(); ok('and not written', rd('old.out')[0x1908:] == w[0x1908:], r)
    cable('Read radio', 'hurt'); pg.wait_for_selector('#dlg', state='hidden', timeout=90000); tab('Settings'); pg.click('text=Put the standard limits back'); cable('Write radio', 'hurt'); r = fin(); W = re.findall('wrote (\\w+)', open('hurt.log').read()); ok('damaged limits on the radio are repaired, in one block', 'without a difference' in r and W == ['1fc0'] and rd('hurt.out')[0x1908:0x1918] == a[0x1908:0x1918], (r, W))
    pg.evaluate("()=>{empty();setCh(0,{...newCh(),name:'ONE'});touch();draw()}"); tab('Settings'); ok('no settings in an empty file', 'no radio settings' in pg.inner_text('.page')); cable('Write radio', 'good'); r = fin(); e = rd('good.out'); ok('the settings stay with a new list', 'without a difference' in r and e[0x808:0x1008] == w[0x808:0x1008] and e[0x1808:] == w[0x1808:] and e[24:0x808] == b'\xff' * 0x7f0, r)
    tab('Firmware'); pg.screenshot(path='fw.png'); ok('no install button', pg.locator('main button', has_text='Install').count() == 0); pg.locator('main button', has_text='Back up').click(); pg.locator('#dx select').select_option(R['good'][1]); pg.click('dialog >> text=Continue'); r = fin(); ok('full backup', 'Backup complete' in r, r); f = [x for x in os.listdir('store') if 'full' in x]; openf('store/' + f[0]); ok('it opens', img() == e)
    def check(sel, k):
        pg.evaluate('dirty=false'); pg.select_option('#radio', sel); tab('Firmware'); pg.click('text=/^Check (radio|again)$/'); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue'); t = time.time()
        while pg.inner_text('#dt') not in ('The right radio', 'Another radio', 'No radio answered') and time.time() - t < 120: pg.wait_for_timeout(200)
        r = pg.inner_text('#dlg'); pg.click('#db button:first-child'); return r
    r = check('uv5rx3', 'good'); ok('check radio', 'The right radio' in r and 'Install' not in r, r); r = check('uv5rx3', 'other'); ok('another UV-5R isn’t one', 'No radio answered' in r, r); r = check('uv13pro', 'good'); ok('and from another page', 'cable is a UV-5RX3' in r, r); ok('checks write nothing', rd('good.out') == e); pg.evaluate('dirty=false'); pg.select_option('#radio', 'uv5rx3')
    openf(IMGS[0]); tab('Channels'); pg.click('tr[data-i="6"]' if len(IMGS) == 1 else 'tr[data-i="1"]'); pg.screenshot(path='ch.png'); tab('Help'); pg.screenshot(path='help.png')
    for r in pg.evaluate("RADIOS.map(r=>r.id)"):
        pg.select_option('#radio', r)
        if r != 'uv5rx3': pg.evaluate("empty();draw()"); ok('copies to the ' + r, pg.evaluate("()=>{const u=RADIOS.find(r=>r.id==='uv5rx3'),L=inDoc(u,()=>all(u.nch,hasCh).map(getCh));return L.filter(c=>typeof R.fit({...c,contact:-1,group:-1})!=='string').length}") > 0); pg.evaluate("img=null;dirty=false")
    ok('no page errors', not errs, errs)
print('all good' if not bad else f'{bad} BAD'); sys.exit(bad)
