# The TD-M8S in the program: files, editing, settings, the button, cable, faults. tdm8s.py radio.img [another.img ...]; made.py makes one.
# BF888=file: a CHIRP file of a real BF-888, which has to be refused
import atexit, base64, json, os, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); IMGS = [os.path.abspath(x) for x in sys.argv[1:]]; T = '/tmp/tm8'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T)
N = 0x3e0; rd = lambda f: open(f, 'rb').read(); meta = lambda b: json.loads(base64.b64decode(b[N + 13:])); a = rd(IMGS[0])[:N]; bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x)[:900], flush=True)
def radio(n, mem, **env):
    open(n, 'wb').write(mem); L = subprocess.Popen([sys.executable, H + '/radio_tdm8s.py', n, n + '.pty'], env={**os.environ, **env})
    while not os.path.exists(n + '.pty') or not rd(n + '.pty'): time.sleep(.05)
    return L, open(n + '.pty').read()
k888 = b'\xff' * 16 + a[:0x100] + b'\xff' * (0x2b0 - 0x110) + bytes([1, 0, 0, 0, 2, 0, 1, 1, 0, 0]) + b'\xff' * 0x106 + bytes([3, 3, 1, 10]) + b'\xff' * 12 + bytes.fromhex('0000f7373031335 0'.replace(' ', '')) + b'\xff' * 8  # as a BF-888 has it
assert len(k888) == N, len(k888)
R = {k: radio(k, *v[:1], **v[1]) for k, v in {'good': (a, {'DEAF': '1'}), 'slow': (a, {'SLOW': '1', 'BOOT': '4'}), 'bf888': (k888, {}), 'other': (a, {'ID': '5033323037332100'}), 'cut': (a, {'CUT': '20'}), 'lose': (a, {'LOSE': '1'}), 'eat': (a, {'EAT': '1'}), 'dead': (a, {'DEAF': '999'})}.items()}
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': ':'.join(p for _, p in R.values()), 'KITSUNE_STORE': T + '/store', 'KITSUNE_UPDATES': T + '/upd', 'KITSUNE_FROM': 'http://127.0.0.1:9/'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
atexit.register(lambda: (S.kill(), [L.kill() for L, _ in R.values()]))
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 860}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'tdm8s')
    img = lambda: bytes(pg.evaluate('Array.from(img)')); built = lambda: bytes(pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"))
    def fin(): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=180000); r = pg.inner_text('#dlg'); pg.click('dialog button.go'); return r
    def cable(what, k): pg.evaluate('dirty=false'); pg.click('header >> text=' + what); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue')
    def openf(f):
        pg.evaluate('dirty=false')
        with pg.expect_file_chooser() as c: pg.click('header >> text=Open…')
        c.value.set_files(f); pg.wait_for_timeout(300)
    for f in IMGS:
        openf(f); ok('opens a file', img() == rd(f)[:N]); print('    ', pg.inner_text('.bar span'), pg.evaluate("[0,7,14,21].map(i=>getCh(i).name)"))
        d = pg.evaluate("()=>{const s=img.slice();for(const i of all(R.nch,hasCh))setCh(i,getCh(i));const d=[];img.forEach((x,i)=>{if(x!==s[i])d.push(i.toString(16)+':'+s[i]+'>'+x)});img.set(s);return d}"); ok('set what get gave changes nothing', not d, d); ok('saves the same file', built()[:N] == rd(f)[:N] and meta(built()) == meta(rd(f)), len(built()))
        d = pg.evaluate("all(R.nch,hasCh).filter(i=>typeof R.fit(getCh(i))==='string').length"); ok('every channel fits', d == 0, d)
        d = pg.evaluate("(async()=>{const F=new Uint8Array(await new Blob(R.build(img)).arrayBuffer());return RADIOS.filter(r=>r!==R&&(r.parse(new Uint8Array(img))||r.parse(F))).map(r=>r.id)})()"); ok('no other radio takes the file', d == [], d)
    for n, x in [('made', k888)] + ([('real', rd(os.environ['BF888']))] if 'BF888' in os.environ else []): ok(f'a BF-888 file is refused ({n})', not pg.evaluate("x=>!!R.parse(new Uint8Array(x))", list(x)))
    openf(IMGS[0]); t = time.time(); cable('Read radio', 'good'); pg.wait_for_selector('#dlg', state='hidden', timeout=60000); ok('read exactly', img() == a); print('     %.1f s' % (time.time() - t))
    cable('Read radio', 'slow'); pg.wait_for_selector('#dlg', state='hidden', timeout=60000); ok('read with a pause in the answer', img() == a)
    q = pg.evaluate("""()=>{const s=img.slice(),r=[];for(const t of['','67.0','141.3','254.1','D023N','D023I','D754I','D645N']){setCh(5,{...getCh(5),txt:t,rxt:''});const a=16*5+10;r.push([t,getCh(5).txt,img[a],img[a+1]])}img.set(s);return r}""")
    ok('tones', all(x[0] == x[1] for x in q) and q[2][2:] == [0x13, 0x14] and q[4][2:] == [0x23, 0x80] and q[5][2:] == [0x23, 0xc0] and q[0][2:] == [255, 255], q)
    pg.evaluate("()=>{setCh(4,{name:'x',rx:46272500,tx:46772500,perm:0,mode:'FM',narrow:false,rxt:'',txt:'D023I',high:false,mid:false,scan:false,busy:true});const c=getCh(1);c.perm=1;setCh(1,c);R.swapCh(0,2);R.delCh(20);touch();draw()}")
    n = pg.evaluate("[getCh(4),[...img.slice(64,80)],getCh(1).perm,hasCh(20)]"); ok('channels', n[0]['name'] == 'GMRS 22R' and n[1][:8] == [0, 0x25, 0x27, 0x46, 0, 0x25, 0x77, 0x46] and n[1][12] & 0x1d == 0x10 and n[2] == 1 and not n[3], n)
    pg.click('nav >> text=Settings'); lab = pg.locator('.set label').all_inner_texts(); print('    ', lab)
    for l in lab:
        if l != 'Startup beep': assert pg.get_by_label(l, exact=True).count() == 1, l
    s0 = img(); pg.get_by_label('Squelch').select_option('5'); pg.get_by_label('Time limit', exact=True).select_option('6'); pg.get_by_label('VOX level').select_option('4'); pg.get_by_label('Key beep').click(); pg.get_by_label('Scan', exact=True).click(); pg.screenshot(path='settings.png', full_page=True)
    pg.click('nav >> text=Buttons'); pg.get_by_label('Side key, pressed').select_option('2'); pg.screenshot(path='buttons.png'); w = img(); ch = {i: w[i] for i in range(N) if w[i] != s0[i]}; ok('only what was set', ch == {0x2c1: 5, 0x2c3: 6, 0x2b4: 4, 0x2c0: s0[0x2c0] ^ 1, 0x2b2: s0[0x2b2] ^ 1, 0x2c2: 2}, ch)
    for k in ('good', 'slow', 'lose'):
        t = time.time(); cable('Write radio', k); r = fin(); print('     %.1f s' % (time.time() - t)); l = open(k + '.log').read()
        ok('written and checked: ' + k, 'without a difference' in r, r); ok('the radio holds what was edited, and the rest untouched: ' + k, rd(k + '.out') == w, [(hex(i), x, y) for i, (x, y) in enumerate(zip(rd(k + '.out'), w)) if x != y]); ok('nothing the radio doesn’t expect: ' + k, not any(x in l for x in ('out of order', 'unexpected', 'bad', 'speed')) and 'written 47' in l, l[:400])
        cable('Write radio', k); r = fin(); ok('a second time there is nothing to write', 'Nothing to write' in r, r)
    cable('Write radio', 'eat'); r = fin(); ok('a change in the calibration is noticed', 'difference' in r and 'without' not in r, r)
    cable('Write radio', 'bf888'); r = fin(); ok('a BF-888 is left alone', 'BF-888' in r and not os.path.exists('bf888.out'), r)
    cable('Write radio', 'other'); r = fin(); ok('a radio with another name is left alone', 'P32073' in r and not os.path.exists('other.out'), r)
    cable('Write radio', 'cut'); r = fin(); ok('a write that breaks off is said', 'didn’t confirm' in r, r); cable('Write radio', 'cut'); r = fin(); ok('and repeated', 'without a difference' in r and rd('cut.out') == w, r)
    cable('Read radio', 'dead'); r = fin(); ok('no answer', 'No answer' in r, r); ok('backups of what was there', any(rd('store/' + f)[:N] == a for f in os.listdir('store')), os.listdir('store'))
    pg.evaluate("()=>{empty();newAt(0)}"); c = pg.evaluate("getCh(0)"); ok('a new channel is FRS 1, narrow', c['name'] == 'FRS 1' and c['narrow'] and c['tx'] == 46256250, c)
    for t in ('Settings', 'Buttons'): pg.click('nav >> text=' + t); ok('no settings in an empty file: ' + t, 'no radio settings' in pg.inner_text('.page'))
    cable('Write radio', 'good'); r = fin(); e = rd('good.out'); ok('the settings stay with a new list', 'without a difference' in r and e[0x160:] == w[0x160:] and e[16:0x160] == b'\xff' * 0x150, r)
    pg.evaluate("()=>{empty();draw()}"); pg.click('nav >> text=Channels'); pg.click('.bar >> text=GMRS…'); pg.click('dialog button.go'); pg.wait_for_selector('dialog >> text=/free slots/'); r = pg.inner_text('#dlg'); pg.click('dialog button.go'); pg.wait_for_timeout(200); L = pg.evaluate("all(R.nch,hasCh).map(getCh)")
    ok('the GMRS list: 22 of 30, 8 to 14 on Low', 'first 22' in r and [c['name'] for c in L] == [f'FRS {i}' for i in range(1, 23)] and [c['high'] for c in L] == [not 7 <= i < 14 for i in range(22)], (r, [(c['name'], c['high']) for c in L]))
    pg.click('nav >> text=Firmware'); pg.screenshot(path='fw.png'); ok('no install button', pg.locator('main button', has_text='Install').count() == 0); pg.locator('main button', has_text='Back up').click(); pg.locator('#dx select').select_option(R['good'][1]); pg.click('dialog >> text=Continue'); r = fin(); ok('full backup', 'Backup complete' in r, r); f = [x for x in os.listdir('store') if 'full' in x]; ok('it opens', (openf('store/' + f[0]), img() == e)[1])
    def check(sel, k):
        pg.evaluate('dirty=false'); pg.select_option('#radio', sel); pg.click('nav >> text=Firmware'); pg.click('text=/^Check radio$/'); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue'); t = time.time()
        while pg.inner_text('#dt') not in ('The right radio', 'Another radio', 'No radio answered') and time.time() - t < 90: pg.wait_for_timeout(200)
        r = pg.inner_text('#dlg'); pg.click('#db button:first-child'); return r
    r = check('tdm8s', 'good'); ok('check radio', 'The right radio' in r, r); r = check('tdm8s', 'bf888'); ok('check: a BF-888 isn’t one', 'No radio answered' in r, r); r = check('uv13pro', 'good'); ok('and from another page', 'cable is a TD-M8S' in r, r); pg.evaluate('dirty=false'); pg.select_option('#radio', 'tdm8s')
    openf(IMGS[0]); pg.click('nav >> text=Channels'); pg.click('tr[data-i="8"]'); pg.screenshot(path='ch.png'); ok('no name field, no Medium', pg.get_by_label('Name', exact=True).count() == 0 and 'Medium' not in pg.inner_text('aside')); pg.click('tr[data-i="10"]', modifiers=['Shift']); ok('no Medium for several', 'Medium' not in pg.inner_text('aside')); pg.click('nav >> text=Help'); pg.screenshot(path='help.png', full_page=True)
    for r in pg.evaluate("RADIOS.map(r=>r.id)"):
        pg.select_option('#radio', r)
        if r != 'tdm8s': pg.evaluate("empty();draw()"); ok('copies to the ' + r, pg.evaluate("()=>{const u=RADIOS.find(r=>r.id==='tdm8s'),L=inDoc(u,()=>all(u.nch,hasCh).map(getCh));return L.filter(c=>typeof R.fit({...c,contact:-1,group:-1})!=='string').length}") == 22); pg.evaluate("img=null;dirty=false")
    ok('no page errors', not errs, errs)
print('all good' if not bad else f'{bad} BAD'); sys.exit(bad)
