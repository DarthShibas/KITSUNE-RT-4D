# RT-752: the Settings, Buttons, FM memory and Zones pages against the real MIKA in its emulator, with a made-up memory.
#   set752.py EMU752 FIXTURE752.py [MIKA.bin]    (both are in MIKA-RT-752: source/emulator, source/tools)
import os, shutil, struct, subprocess, sys, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); A = [os.path.abspath(x) for x in sys.argv[1:]]; T = '/tmp/set752'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T)
FW = A[2] if len(A) > 2 else next(C + '/firmware/' + f for f in os.listdir(C + '/firmware') if f.endswith('_RT-752.bin')); MCU, SPI = 's0.mcu', 's0.spi'; rd = lambda f: open(f, 'rb').read()
def emu(mcu, spi, tag, script):
    p = subprocess.Popen([A[0], mcu, spi], stdin=subprocess.PIPE, stdout=open(tag + '.txt', 'w'), text=True); p.stdin.write(f'adc 8 3050\n{script}\nsave {tag}.mcu {tag}.spi\nstat\n'); p.stdin.close(); return p
subprocess.run([sys.executable, A[1], 'mcu.bin', 'spi.bin', FW], check=True); emu('mcu.bin', 'spi.bin', 's0', 'run 9000').wait()	# MIKA's first start
def session(mcu, spi, tag, work):
    if os.path.exists('pty.name'): os.remove('pty.name')
    r = emu(mcu, spi, tag, 'run 3000\nidle 4\npty\nrun 6000')
    while not os.path.exists('pty.name') or not rd('pty.name'): time.sleep(.1)
    s = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': open('pty.name').read(), 'KITSUNE_STORE': T + '/store', 'KITSUNE_UPDATES': T + '/u'}, stdout=subprocess.PIPE, text=True); url = s.stdout.readline().strip()
    try:
        with sync_playwright() as P:
            b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 760}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'rt752'); work(pg); ok(tag + ': no errors on the page', not errs); pg.evaluate("dirty=false;keep()"); b.close()
        r.wait(60)
    finally: s.kill(); r.kill()
def finish(pg): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=300000); print('  ', pg.inner_text('#dlg')[:150].replace('\n', ' | ')); pg.click('dialog button.go')
bad = 0
def ok(t, c, x=''):
    global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else x, flush=True)
def msum(d):
    c = 0x5AA5
    for x in d[:148]: c = (((c << 1 | c >> 15) & 0xffff) + x) & 0xffff
    return c
def newest(s):
    L = [s[a:a + 152] for a in (0x3F0000, 0x3F1000)]; L = [d for d in L if d[:4] == struct.pack('<I', 0x4D4B3739) and msum(d) == d[148] | d[149] << 8]
    return max(L, key=lambda d: d[4] | d[5] << 8) if L else None
def read(pg): pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('tbody tr', timeout=120000)
def write(pg): pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); finish(pg)
lim = [9, 9, 1, 11, 6, 1, 6, 1, 14, 14, 1, 1, 4, 1, 1, 4, 3, 1, 1, 4]; want = {}
# on the page from the top: side key 1 press, hold, side key 2 press, hold, MODE hold, yellow left press, hold, yellow right press, hold, * press, # press, hold, 1 to 9 and 0 held, UP and DOWN, knob
BUT = [9, 3, 5, 20, 17, 6, 1, 2, 15, 12, 14, 7, 10, 14, 1, 8, 12, 2, 9, 3, 16, 7, 1, 1]
def change(pg):
    read(pg); pg.click('nav >> text=Settings'); pg.wait_for_selector('.set'); pg.screenshot(path='set.png')
    sel, box = pg.locator('.set select'), pg.locator('.set input[type=checkbox]'); ok('27 settings and the DTMF code', sel.count() + box.count() == 27 and pg.locator('.set input:not([type=checkbox])').count() == 1)
    counts = sorted(sel.nth(i).locator('option').count() for i in range(sel.count())); more = [10, 2, 5, 4, 1]	# zone, scan resumes, VOX, VOX ends after, channels show
    ok('as many choices as the firmware has', counts == sorted(x + 1 for x in [y for i, y in enumerate(lim) if i not in (8, 9) and y > 1] + more), counts)
    before = pg.evaluate('Array.from(img.slice(33126,33146))'); want['before'] = before
    for i in range(sel.count()):
        n = sel.nth(i).locator('option').count(); sel.nth(i).select_option(index=n - 1 if int(sel.nth(i).input_value()) != n - 1 else 0)
    for i in range(box.count()): box.nth(i).click()
    d = pg.locator('.set input:not([type=checkbox])').first; d.fill('12x'); d.press('Tab'); ok('a wrong DTMF code is refused', 'bad' in (d.get_attribute('class') or '')); d.fill('12ab*#90'); d.press('Tab')
    want['v'] = pg.evaluate(f'Array.from(img.slice({33126},{33146}))'); ok('every setting changed on the page', all(a != b for i, (a, b) in enumerate(zip(before, want['v'])) if i not in (8, 9)))
    f = pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"); ok('a saved file keeps the settings', pg.evaluate("f=>{const p=R.parse(new Uint8Array(f));return [...p.img.slice(33126,33146)].join()===[...img.slice(33126,33146)].join()}", f))
    pg.click('nav >> text=FM memory'); g = lambda k: pg.locator('aside input').nth(k)
    for nm, mhz in (('Rock 101', '101.3'), ('WAMC', '98.1')): pg.click('text=New station'); g(0).fill(nm); g(0).press('Tab'); g(1).fill('120'); g(1).press('Tab'); ok('FM out of range is refused', 'bad' in (g(1).get_attribute('class') or '')); g(1).fill(mhz); g(1).press('Tab')
    pg.click('text=Sort by frequency'); pg.screenshot(path='fm.png'); f = pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"); ok('a saved file keeps the stations', pg.evaluate("f=>{const p=R.parse(new Uint8Array(f));return p.img.length===img.length&&[...p.img.slice(33272)].join()===[...img.slice(33272)].join()}", f))
    pg.click('nav >> text=Buttons'); pg.wait_for_selector('.set'); pg.screenshot(path='btn.png'); bs = pg.locator('.set select'); ok('press and hold of every button, two directions', bs.count() == 4 + 1 + 4 + 1 + 2 + 10 + 2)
    get = lambda: pg.evaluate('Array.from(img.slice(33120,33272))')
    x = get(); pg.click('text=Swap press and hold on the side keys'); y = get(); ok('swap press and hold', [y[14], y[15], y[112], y[113]] == [x[112], x[113], x[14], x[15]])
    pg.click('text=Swap side key 1 and 2'); z = get(); ok('swap the side keys', [z[14], z[15], z[112], z[113]] == [y[15], y[14], y[113], y[112]])
    pg.click('button:has-text("Standard buttons")'); ok('standard buttons', get() == x)
    for i, v in enumerate(BUT): bs.nth(i).select_option(str(v))
    want['v'] = pg.evaluate('Array.from(img.slice(33126,33146))'); want['b'] = get()[102:122]; ok('buttons differ from the standard', want['b'] != x[102:122] and get()[26:28] == [1, 1])
    f = pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"); ok('a saved file keeps the buttons', pg.evaluate("f=>{const p=R.parse(new Uint8Array(f));return [...p.img.slice(33222,33242)].join()===[...img.slice(33222,33242)].join()}", f))
    write(pg)
def again(pg): read(pg); ok('read again: the radio has them', pg.evaluate('Array.from(img.slice(33126,33146))') == want['v'] and pg.evaluate("gname(33120+84,16)") == '12AB*#90'); write(pg)
session(MCU, SPI, 's1', change); a, b = rd(SPI), rd('s1.spi'); n = newest(b)
ok('the radio kept its settings block, valid', n is not None); ok('MIKA accepted and runs with every value', list(n[6:26]) == want['v']); ok('VOX and the recorder', list(n[122:125]) == [5, 4, 1]); ok('FM stations', b[0x3E8080:0x3E8098] == b'\xd5\x03WAMC      ' + b'\xf5\x03Rock 101  '); ok('MIKA kept every button', list(n[102:122]) == want['b'] and list(n[26:28]) == [1, 1]); ok('DTMF code', n[84:102].rstrip(b'\0') == b'12AB*#90')
ok('only the settings and the stations changed', b[0x1000:0x3E0000] == a[0x1000:0x3E0000] and b[0x3F2000:] == a[0x3F2000:])
session('s1.mcu', 's1.spi', 's2', again); ok('writing the same again changes nothing', rd('s2.spi')[0x1000:0x3F2000] == b[0x1000:0x3F2000])
# channels and zones
def big(pg):
    read(pg); ok('room for 999', pg.evaluate('R.nch') == 999); want['n'] = pg.evaluate('all(R.nch,i=>hasCh(i)&&![2,511,512,700,998].includes(i)).length')
    pg.evaluate("()=>{const n={...newCh(),mode:'FM',rx:14652000,tx:14652000,perm:0,high:true,scan:true};for(const i of[2,511,512,700,998])setCh(i,{...n,name:'TEST '+(i+1),rx:14600000+i*500,tx:14600000+i*500});touch();draw()}")
    pg.click('nav >> text=Zones'); f = pg.locator('.set input'); f.nth(0).fill('Local'); f.nth(0).press('Tab'); f.nth(1).fill('3, 512-513, 999'); f.nth(1).press('Tab'); f.nth(3).fill('1-2 700-705'); f.nth(3).press('Tab'); pg.screenshot(path='zones.png')
    ok('zones on the page', pg.evaluate("[inZone(1),inZone(2)]".replace('inZone', 'zz')) == [[2, 511, 512, 998], [0, 1, 700]] if pg.evaluate("(()=>{window.zz=z=>all(R.nch,i=>hasCh(i)&&getCh(i).zone===z);return true})()") else False)
    f = pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"); ok('a saved file has all of it', pg.evaluate("f=>{const p=R.parse(new Uint8Array(f));return p.img.slice(0,33120).every((x,i)=>x===img[i]||i>=16000&&i<17024)}", f)); write(pg); pg.click('nav >> text=Channels')
def big2(pg): read(pg); ok('read back', pg.evaluate("[2,511,512,700,998].map(i=>getCh(i).name+getCh(i).zone).join()") == 'TEST 31,TEST 5121,TEST 5131,TEST 7012,TEST 9991' and pg.evaluate('all(R.nch,hasCh).length') == want['n'] + 5 and pg.evaluate("R.sets()[0].name") == 'Local'); write(pg)
session('s1.mcu', 's1.spi', 's4', big); c = rd('s4.spi'); ok("Radtel's lists and everything else unchanged", c[0x1000:0x3E0000] == b[0x1000:0x3E0000]); session('s4.mcu', 's4.spi', 's5', big2)
print('failed:', bad); sys.exit(bad > 0)
