# The RT-900 BT in the program: files, editing, settings, buttons, cable, faults. rt900bt.py radio.img [another.img ...]
import atexit, base64, json, os, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); IMGS = [os.path.abspath(x) for x in sys.argv[1:]]; T = '/tmp/t900'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T)
N = 0xf280; rd = lambda f: open(f, 'rb').read(); meta = lambda b: json.loads(base64.b64decode(b[N + 13:])); a = rd(IMGS[0])[:N]; bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x)[:900], flush=True)
def radio(n, mem, **env):
    open(n, 'wb').write(mem); L = subprocess.Popen([sys.executable, H + '/radio_rt900bt.py', n, n + '.pty'], env={**os.environ, **env})
    while not os.path.exists(n + '.pty') or not rd(n + '.pty'): time.sleep(.05)
    return L, open(n + '.pty').read()
R = {k: radio(k, a, **e) for k, e in {'good': {'DEAF': '1'}, 'slow': {'BOOT': '6'}, 'other': {'BANDS': '01360174040004800200026003500390'}, 'cut': {'CUT': '100'}, 'lose': {'LOSE': '1'}, 'dead': {'DEAF': '999'}}.items()}
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': ':'.join(p for _, p in R.values()), 'KITSUNE_STORE': T + '/store', 'KITSUNE_UPDATES': T + '/upd', 'KITSUNE_FROM': 'http://127.0.0.1:9/'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
atexit.register(lambda: (S.kill(), [L.kill() for L, _ in R.values()]))
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 860}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'rt900bt')
    img = lambda: bytes(pg.evaluate('Array.from(img)')); built = lambda: bytes(pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"))
    def fin(): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=180000); r = pg.inner_text('#dlg'); pg.click('dialog button.go'); return r
    def cable(what, k): pg.evaluate('dirty=false'); pg.click('header >> text=' + what); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue')
    def openf(f):
        pg.evaluate('dirty=false')
        with pg.expect_file_chooser() as c: pg.click('header >> text=Open…')
        c.value.set_files(f); pg.wait_for_timeout(500)
    for f in IMGS:
        openf(f); ok('opens a file', pg.locator('tbody tr').count() >= 999 and img() == rd(f)[:N]); print('    ', pg.inner_text('.bar span'))
        d = pg.evaluate("()=>{const s=img.slice();for(const i of all(R.nch,hasCh))setCh(i,getCh(i));const d=[];img.forEach((x,i)=>{if(x!==s[i])d.push(i.toString(16)+':'+s[i]+'>'+x)});img.set(s);return d}"); ok('set what get gave changes nothing', not d, d[:12]); ok('saves the same file', built()[:N] == rd(f)[:N] and meta(built()) == meta(rd(f)), len(built()))
        d = pg.evaluate("all(R.nch,hasCh).filter(i=>typeof R.fit(getCh(i))==='string').length"); ok('every channel fits', d == 0, d)
        d = pg.evaluate("(async()=>{const F=new Uint8Array(await new Blob(R.build(img)).arrayBuffer());return RADIOS.filter(r=>r!==R&&(r.parse(new Uint8Array(img))||r.parse(F))).map(r=>r.id)})()"); ok('no other radio takes the file', d == [], d)
    pg.evaluate("window.FF=n=>{const d=new Uint8Array(n).fill(255);d.set(img.subarray(0,Math.min(n,img.length)));return !!R.parse(d)}"); ok('takes a .bin of 62,032 or 62,080 bytes only', pg.evaluate('[62032,62080,62000,65536].map(FF)') == [True, True, False, False])
    openf(IMGS[0]); t = time.time(); cable('Read radio', 'good'); pg.wait_for_selector('#dlg', state='hidden', timeout=60000); ok('read exactly', img() == a); print('     %.1f s' % (time.time() - t))
    pg.evaluate("""()=>{const F=free(R.nch,hasCh);window.F=F;setCh(F,{name:'NEW CHANNEL1',rx:14658000,tx:14598000,perm:0,mode:'FM',narrow:true,rxt:'D645I',txt:'100.0',high:false,mid:true,scan:true,busy:true});
      setCh(998,{name:'LAST',rx:12150000,tx:12150000,perm:0,mode:'AM',narrow:false,rxt:'',txt:'',high:false,mid:false,scan:false});const c=getCh(1);c.perm=1;setCh(1,c);R.swapCh(0,2);R.delCh(3);touch();draw()}""")
    n = pg.evaluate("[getCh(F),getCh(998),[...img.slice(32*F,32*F+32)],[...img.slice(32*998,32*998+20)]]"); print('    ', n)
    ok('a new channel', n[0] == {'name': 'NEW CHANNEL1', 'rx': 14658000, 'tx': 14598000, 'perm': 0, 'mode': 'FM', 'narrow': True, 'rxt': 'D645I', 'txt': '100.0', 'high': False, 'mid': True, 'scan': True, 'busy': True} and n[2][:4] == [0, 0x80, 0x65, 0x14] and n[2][14:16] == [1, 0x4c], n)
    ok('an air band channel is AM, Low is 2, and it doesn’t transmit', n[1]['mode'] == 'AM' and n[1]['perm'] == 1 and n[3][4:8] == [255] * 4 and n[3][14:16] == [2, 2], n)
    q = pg.evaluate("()=>{const s=img.slice(),r=[],b=()=>img[32*998+15]&2;img[32*998+15]&=0xfd;r.push(getCh(998).mode);let c=getCh(998);c.rx=c.tx=2712500;setCh(998,c);r.push(getCh(998).mode,b());c=getCh(998);c.mode='FM';setCh(998,c);r.push(getCh(998).mode,b());img.set(s);return r}"); ok('AM stays AM outside the air band, and FM is FM', q == ['AM', 'AM', 2, 'FM', 0], q)
    pg.click('nav >> text=Settings'); lab = pg.locator('.set label').all_inner_texts(); print('     %d settings' % len(lab))
    for l in lab:
        if l != 'Startup beep': assert pg.get_by_label(l, exact=True).count() == 1, l	# that one says that there is no switch
    s0 = img(); pg.get_by_label('Squelch').select_option('7'); pg.get_by_label('Time limit', exact=True).select_option('3'); pg.get_by_label('Roger beep').select_option('2'); pg.get_by_label('Side B shows', exact=True).select_option('1'); pg.get_by_label('Noise reduction').click(); pg.screenshot(path='settings.png', full_page=True)
    pg.click('nav >> text=Buttons'); pg.get_by_label('Side key 1 (PF2), pressed').select_option('1'); pg.get_by_label('Side key 2 (PF3), pressed').select_option('4'); pg.screenshot(path='buttons.png')
    w = img(); ch = {i for i in range(N) if w[i] != s0[i]}; ok('only what was set', ch <= {0x9000, 0x9005, 0x9017, 0x901a, 0x9031, 0x902a, 0x902c} and w[0x902a] == 1 and w[0x902c] == 4 and w[0x9000] == 7, [hex(x) for x in ch])
    keep = lambda e, m: e[0x7ce0:0x8040] == a[0x7ce0:0x8040] and e[0xa140:] == a[0xa140:]
    for k in ('good', 'slow', 'lose'):
        t = time.time(); cable('Write radio', k); r = fin(); print('     %.1f s' % (time.time() - t)); e = rd(k + '.out'); l = open(k + '.log').read()
        ok('written and checked: ' + k, 'without a difference' in r, r); ok('the radio holds what was edited: ' + k, e[:0x7ce0] == w[:0x7ce0] and e[0x9000:0x9040] == w[0x9000:0x9040] and e[0xa000:0xa140] == w[0xa000:0xa140])
        ok('VFOs, hidden mode and calibration untouched: ' + k, keep(e, w)); ok('nothing the radio doesn’t expect: ' + k, not any(x in l for x in ('out of order', 'unexpected', 'bad', 'speed')) and 'written 507' in l, l[:400])
        cable('Write radio', k); r = fin(); ok('a second time there is nothing to write', 'Nothing to write' in r, r)
    cable('Write radio', 'other'); r = fin(); ok('a radio with other bands is left alone', 'in another way' in r and '0136017404' in r and not os.path.exists('other.out'), r)
    cable('Write radio', 'cut'); r = fin(); ok('a write that breaks off is said', 'incomplete' in r, r); time.sleep(1.5)
    cable('Write radio', 'cut'); r = fin(); ok('and repeated', 'without a difference' in r and rd('cut.out')[:0x7ce0] == w[:0x7ce0], r)
    cable('Read radio', 'dead'); r = fin(); ok('no answer', 'No answer' in r, r)
    ok('backups of what was there', any(rd('store/' + f)[:N] == a for f in os.listdir('store')), os.listdir('store'))
    pg.evaluate("()=>{empty();setCh(0,{...newCh(),name:'ONE'});touch();draw()}")
    for t in ('Settings', 'Buttons'): pg.click('nav >> text=' + t); ok('no settings in an empty file: ' + t, 'no radio settings' in pg.inner_text('.page'))
    cable('Write radio', 'good'); r = fin(); e = rd('good.out'); ok('the settings stay with a new list', 'without a difference' in r and e[0x7ce0:] == w[0x7ce0:] and e[32:0x7ce0] == b'\xff' * (0x7ce0 - 32), r)
    pg.click('nav >> text=Firmware'); pg.screenshot(path='fw.png'); ok('no install button', pg.locator('main button', has_text='Install').count() == 0); pg.click('text=Back up 61 KB'); pg.locator('#dx select').select_option(R['good'][1]); pg.click('dialog >> text=Continue'); r = fin(); ok('full backup', 'Backup complete' in r, r); f = [x for x in os.listdir('store') if 'full' in x]; ok('it opens', (openf('store/' + f[0]), img() == e)[1])
    def check(sel, k):
        pg.evaluate('dirty=false'); pg.select_option('#radio', sel); pg.click('nav >> text=Firmware'); pg.click('text=/^Check radio$/'); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue'); t = time.time()
        while pg.inner_text('#dt') not in ('The right radio', 'Another radio', 'No radio answered') and time.time() - t < 90: pg.wait_for_timeout(200)
        r = pg.inner_text('#dlg'); pg.click('#db button:first-child'); return r
    r = check('rt900bt', 'good'); ok('check radio', 'The right radio' in r and 'Install' not in r, r); time.sleep(1.2); r = check('rt900bt', 'other'); ok('check finds another one', 'No radio answered' in r, r); r = check('uv13pro', 'good'); ok('and from another page', 'cable is an RT-900 BT' in r, r); pg.evaluate('dirty=false'); pg.select_option('#radio', 'rt900bt')
    openf(IMGS[0]); pg.click('nav >> text=Channels'); pg.click('tr[data-i="1"]'); pg.screenshot(path='ch.png')
    for r in pg.evaluate("RADIOS.map(r=>r.id)"):
        pg.select_option('#radio', r)
        for t in pg.locator('nav button').all_inner_texts(): pg.click(f'nav >> text="{t}"')
        if r != 'rt900bt': pg.evaluate("empty();draw()"); ok('copies to the ' + r, pg.evaluate("()=>{const u=RADIOS.find(r=>r.id==='rt900bt'),L=inDoc(u,()=>all(u.nch,hasCh).map(getCh));return L.filter(c=>typeof R.fit({...c,contact:-1,group:-1})!=='string').length}") > 0); pg.evaluate("img=null;dirty=false")
    ok('no page errors', not errs, errs)
print('all good' if not bad else f'{bad} BAD'); sys.exit(bad)
