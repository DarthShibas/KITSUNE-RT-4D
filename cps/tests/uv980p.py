# The KG-UV980P in the program: files, every setting, FM, buttons, cable, faults. uv980p.py radio.img [another.img ...]   (made.py uv980p radio.img)
import atexit, base64, json, os, re, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); IMGS = [os.path.abspath(x) for x in sys.argv[1:]]; T = '/tmp/t980'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T); bad = 0
rd = lambda f: open(f, 'rb').read(); N = 0x8000; a = rd(IMGS[0])[:N]; meta = lambda b: json.loads(base64.b64decode(b[N + 13:].lstrip(b'\0\1')))
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else x, flush=True)
def radio(n, mem, **env):
    open(n, 'wb').write(mem); L = subprocess.Popen([sys.executable, H + '/radio_uv980p.py', n, n + '.pty'], env={**os.environ, **env})
    while not os.path.exists(n + '.pty') or not rd(n + '.pty'): time.sleep(.05)
    return L, open(n + '.pty').read()
gx = bytearray(a); gx[0x68:0x6c] = b'\xff' * 4; gx[0x80:0x84] = b'\xff' * 4
R = {k: radio(k, m, **e) for k, m, e in [('good', a, {'DEAF': '1'}), ('noisy', a, {'BAD': '40'}), ('relative', bytes(gx), {}), ('other', a, {'NAME': 'KG-UV920R'}), ('cut', a, {'CUT': '3'}), ('dead', a, {'DEAF': '999'})]}
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': ':'.join(p for _, p in R.values()), 'KITSUNE_STORE': T + '/store', 'KITSUNE_UPDATES': T + '/upd', 'KITSUNE_FROM': 'http://127.0.0.1:9/'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
atexit.register(lambda: (S.kill(), [L.kill() for L, _ in R.values()]))
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 860}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'uv980p')
    img = lambda: bytes(pg.evaluate('Array.from(img)')); built = lambda: bytes(pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"))
    def fin(): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=120000); r = pg.inner_text('#dlg'); pg.click('dialog button.go'); return r
    def cable(what, k): pg.evaluate('dirty=false'); pg.click('header >> text=' + what); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue')
    def openf(f):
        pg.evaluate('dirty=false')
        with pg.expect_file_chooser() as c: pg.click('header >> text=Open…')
        c.value.set_files(f); pg.wait_for_timeout(500)
    tab = lambda t: pg.click(f'nav >> text="{t}"')
    for f in IMGS:
        tab('Channels'); openf(f); ok('opens a file', img() == rd(f)[:N]); print('    ', pg.inner_text('.bar span'))
        d = pg.evaluate("()=>{const s=img.slice();for(const i of all(R.nch,hasCh))setCh(i,getCh(i));const d=[];img.forEach((x,i)=>{if(x!==s[i])d.push(i.toString(16)+':'+s[i]+'>'+x)});img.set(s);return d}"); ok('set what get gave changes nothing', not d, d[:12])
        ok('saves the same file', built()[:N] == rd(f)[:N] and meta(built()) == meta(rd(f))); d = pg.evaluate("all(R.nch,hasCh).filter(i=>typeof R.fit(getCh(i))==='string').length"); ok('every channel fits', d == 0, d)
        for t in ('Settings', 'Buttons', 'FM memory', 'Scan groups', 'VFO'): tab(t); u = pg.locator('option', has_text='as on the radio (').all_inner_texts(); ok(f'{t}: every value is known', not u, u)
        n = pg.evaluate("(async()=>{const F=new Uint8Array(await new Blob(R.build(img)).arrayBuffer());return RADIOS.filter(r=>r!==R&&(r.parse(new Uint8Array(img))||r.parse(F))).map(r=>r.id)})()"); ok('no other radio takes the file', n == [], n)
    openf(IMGS[0]); t = time.time(); cable('Read radio', 'good'); pg.wait_for_selector('#dlg', state='hidden', timeout=90000); ok('read exactly, %.1f s' % (time.time() - t), img() == a)
    cable('Read radio', 'noisy'); pg.wait_for_selector('#dlg', state='hidden', timeout=120000); ok('wrong sums are asked for again', img() == a)
    # every control on every page: a change, and only bytes the radio's own program writes
    MAP = [(0x4c, 12), (0x60, 44), (0x740, 40), (0x830, 208), (0x900, 8), (0x940, 128)]; seen = {}
    for t in ('Settings', 'Buttons', 'Scan groups', 'VFO'):
        tab(t); n = pg.locator('.page input, .page select').count(); dead = []; out = []; L = pg.evaluate("[...document.querySelectorAll('.page input, .page select')].map(e=>e.getAttribute('aria-label')||e.labels[0]?.textContent)"); ok(f'{t}: {n} settings, each with its own name', len(set(L)) == n and all(L), L)
        for i in range(n):
            pg.evaluate("s=>img.set(s)", list(a)); pg.evaluate('draw()')
            pg.evaluate("""i=>{const e=[...document.querySelectorAll('.page input, .page select')][i],n=e.getAttribute('aria-label')||e.labels[0].textContent;if(e.tagName==='SELECT')e.value=[...e.options].find(o=>o.value!==e.value).value;else if(e.type==='checkbox')e.checked=!e.checked;
              else{const v=e.value,T=/tone/i.test(n)?['100.0','D023N']:/ID|Password|Code/.test(n)?['654321']:!/volt/i.test(n)&&/^[\\d.]+$/.test(v)?(/listens|sleeps/.test(n)?[+v+10]:[+v+1,+v-1]).map(String):/volt/i.test(n)?['10.2']:['NEW'];e.value=T.find(x=>x!==v);e.onchange();if(e.classList.contains('bad')){e.value=T[1]||v}}if(e.onchange)e.onchange({target:e})}""", i)
            w = img(); d = [k for k in range(N) if w[k] != a[k]]
            if not d: dead.append(L[i])
            if any(not any(x <= k < x + y for x, y in MAP) for k in d) or len(d) > 16: out.append((L[i], d[:9]))
            seen.setdefault(tuple(d), []).append(L[i])
        ok(f'{t}: each changes something', not dead, dead); ok(f'{t}: and nothing else', not out, out)
    pg.evaluate("s=>{img.set(s);draw()}", list(a))
    # FM: 20 places, big-endian, no names
    tab('FM memory'); ok('20 stations', pg.locator('tbody tr').count() == 20); pg.locator('tbody tr').nth(0).click(); pg.locator('aside input').first.fill('90.3'); pg.locator('aside input').first.press('Tab'); ok('a frequency', img()[0x740:0x742] == (9030).to_bytes(2, 'big'))
    pg.locator('aside input').first.fill('89.1'); pg.locator('aside input').first.press('Tab'); ok('one that is there already is refused', img()[0x740:0x742] == (9030).to_bytes(2, 'big'))
    for _ in range(17): pg.locator('tbody tr').nth(3).click(); pg.click('aside >> text=Delete')
    ok('three left', pg.locator('tbody tr').count() == 3); f = built(); L = [int.from_bytes(f[0x740 + 2 * i:0x742 + 2 * i], 'big') for i in range(20)]; ok('empty places get the first station in a file', L == [9030, 8910, 9010] + [9030] * 17, L)
    with pg.expect_file_chooser() as c: pg.click('.bar >> text=Import CSV')
    c.value.set_files({'name': 'x.csv', 'mimeType': 'text/csv', 'buffer': b'Station,MHz\nOne,100.1\nTwo,90.3\n'}); pg.wait_for_selector('dialog >> text=/^Add$/'); r = pg.inner_text('#dlg'); pg.click('dialog >> text=/^Add$/'); ok('CSV: adds the new one, says that names stay behind', pg.locator('tbody tr').count() == 4 and 'no names' in r, r)
    pg.click('text=New station'); pg.click('text=New station'); ok('new stations never hide behind another', pg.locator('tbody tr').count() == 6); pg.screenshot(path='fm.png')
    tab('Buttons'); pg.get_by_label('Key A').select_option(label='Scan'); pg.get_by_label('Key PF1').select_option(label='Monitor'); ok('keys', (img()[0x8f0], img()[0x8d7]) == (8, 3)); pg.screenshot(path='buttons.png')
    tab('Settings'); pg.get_by_label('Squelch, side B').select_option('5'); pg.get_by_label('Your text').fill('HELLO'); pg.get_by_label('Your text').press('Tab'); pg.screenshot(path='settings.png'); ok('text as the radio has it', img()[0x50:0x58] == bytes(ord(c) - 48 for c in 'HELLO') + b'PPP')
    pg.evaluate("()=>{const F=free(R.nch,hasCh);setCh(F,{name:'NEW CH 1',rx:14658000,tx:14598000,perm:0,mode:'FM',narrow:true,rxt:'D645I',txt:'100.0',high:false,mid:true,scan:true});setCh(998,{...newCh(),name:'THE LAST',rx:44600000,tx:44600000});const c=getCh(1);c.perm=1;setCh(1,c);R.swapCh(0,2);R.delCh(1);touch();draw()}"); w = img(); open('edited.img', 'wb').write(built())
    full = bytes(built()[:N])
    ok('the channel in use moves along', w[0x8a1:0x8a3] == b'\0\x30' if a[0x8a1:0x8a3] == b'\0\x10' else True); k = R['good']; cable('Write radio', 'good'); r = fin(); ok('written and checked', 'without a difference' in r, r); g = rd('good.out')
    df = [hex(i) for i in range(N) if g[i] != full[i]]; ok('the radio holds what was edited', set(df) <= {'0x8a1', '0x8a2', '0x8a4', '0x8a5', '0x8a6', '0x8a7'}, df); used = [i for i in range(999) if g[0xa00 + 16 * i:][:4] != b'\xff' * 4]; ok('both sides are on a channel that exists', all(int(g[x:x + 2].hex()) // 10 - 1 in used for x in (0x8a1, 0x8a4)))
    l = open('good.log').read(); W = re.findall(r'write (\w+) (\d+)', l); ok(f'only what differs was sent, {len(W)} blocks', 0 < len(W) < 40 and 'wrong' not in l and 'not in' not in l, W); ok('what isn\'t known is untouched', g[:0x4c] == a[:0x4c] and g[0x90:0x740] == a[0x90:0x740] and g[0x7400:] == a[0x7400:])
    cable('Write radio', 'good'); r = fin(); ok('a second time there is nothing to write', 'Nothing to write' in r, r)
    cable('Write radio', 'other'); r = fin(); ok('another radio is left alone', 'KG-UV920R' in r and 'write' not in open('other.log').read(), r); cable('Write radio', 'relative'); r = fin(); ok('a relative is left alone', '10 m' in r and 'left alone' in r and 'write' not in open('relative.log').read(), r)
    cable('Write radio', 'cut'); r = fin(); ok('a write that breaks off is said', 'incomplete' in r or 'without a difference' in r, r); cable('Write radio', 'cut'); r = fin(); ok('and it ends well', ('without a difference' in r or 'Nothing to write' in r) and rd('cut.out')[0xa00:] == g[0xa00:], r)
    cable('Read radio', 'dead'); r = fin(); ok('no answer', 'No answer' in r, r); ok('backups are exact', any(rd('store/' + f)[:N] == a for f in os.listdir('store')))
    pg.evaluate("()=>{empty();setCh(4,{...newCh(),name:'ONE'});touch();draw()}"); tab('Settings'); ok('no settings in an empty file', 'no radio settings' in pg.inner_text('.page')); cable('Write radio', 'good'); r = fin(); e = rd('good.out')
    ok('the settings stay with a new list', 'without a difference' in r and all(e[i] == g[i] for i in range(0xa00) if i not in (0x8a1, 0x8a2, 0x8a4, 0x8a5, 0x8a6, 0x8a7)), r); ok('both sides go to its one channel', e[0x8a1:0x8a3] == e[0x8a4:0x8a6] == b'\0\x50', e[0x8a1:0x8a3]); ok('the FM stations stay', e[0x740:0x768] == g[0x740:0x768])
    tab('Firmware'); ok('no install button', pg.locator('main button', has_text='Install').count() == 0); pg.click('text=Back up 32 KB'); pg.locator('#dx select').select_option(R['good'][1]); pg.click('dialog >> text=Continue'); r = fin(); ok('full backup', 'Backup complete' in r, r); f = [x for x in os.listdir('store') if 'full' in x]; openf('store/' + f[0]); ok('it opens', img() == e)
    def check(sel, k):
        pg.evaluate('dirty=false'); pg.select_option('#radio', sel); tab('Firmware'); pg.click('text=/^Check (radio|again)$/'); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue'); t = time.time()
        while pg.inner_text('#dt') not in ('The right radio', 'Another radio', 'No radio answered') and time.time() - t < 90: pg.wait_for_timeout(200)
        r = pg.inner_text('#dlg'); pg.click('#db button:first-child'); return r
    r = check('uv980p', 'good'); ok('check radio', 'The right radio' in r and 'Install' not in r, r); r = check('uv980p', 'relative'); ok('a relative is not the right one', 'No radio answered' in r, r); r = check('uv13pro', 'good'); ok('and from another page', 'cable is a KG-UV980P' in r, r); pg.select_option('#radio', 'uv980p')
    ok('checks write nothing', rd('good.out') == e); openf(IMGS[0]); tab('Channels'); pg.click('tr[data-i="1"]'); pg.screenshot(path='ch.png'); ok('no page errors', not errs, errs)
print('all good' if not bad else f'{bad} BAD'); sys.exit(bad)
