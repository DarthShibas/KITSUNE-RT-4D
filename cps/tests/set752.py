# RT-752: the Settings and Buttons pages against the real MIKA in the emulator. set752.py EMU_DIR CPS_DIR mcu_with_mika.bin spi4m.bin
import os, sys, struct
src = open(os.path.dirname(os.path.abspath(__file__)) + '/e752.py').read()
A = [os.path.abspath(x) for x in sys.argv[1:5]]; sys.argv = ['x', *A, A[2]]; exec(src[:src.index("if os.environ.get('BACKUP'")])
bad = 0
def ok(t, c):
    global bad; bad += not c; print('ok  ' if c else 'FAIL', t)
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
    sel, box = pg.locator('.set select'), pg.locator('.set input[type=checkbox]'); ok('24 settings and the DTMF code', sel.count() + box.count() == 24 and pg.locator('.set input:not([type=checkbox])').count() == 1)
    lm = [x for i, x in enumerate(lim) if i not in (8, 9)]; counts = sorted(sel.nth(i).locator('option').count() for i in range(sel.count())); ok('as many choices as the firmware has', counts == sorted([x + 1 for x in lm if x != 1] + [2, 3, 6, 5]))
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
    pg.click('text=Standard buttons'); ok('standard buttons', get() == x)
    for i, v in enumerate(BUT): bs.nth(i).select_option(str(v))
    want['v'] = pg.evaluate('Array.from(img.slice(33126,33146))'); want['b'] = get()[102:122]; ok('buttons differ from the standard', want['b'] != x[102:122] and get()[26:28] == [1, 1])
    f = pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"); ok('a saved file keeps the buttons', pg.evaluate("f=>{const p=R.parse(new Uint8Array(f));return [...p.img.slice(33222,33242)].join()===[...img.slice(33222,33242)].join()}", f))
    write(pg)
def again(pg): read(pg); ok('read again: the radio has them', pg.evaluate('Array.from(img.slice(33126,33146))') == want['v'] and pg.evaluate("gname(33120+84,16)") == '12AB*#90'); write(pg)
def stock(pg): read(pg); pg.click('nav >> text=Settings'); ok('without MIKA: an explanation, no switches', 'There are no MIKA settings' in pg.inner_text('.set') and pg.locator('.set select').count() == 0); pg.evaluate("()=>{const c=getCh(0);c.name='X';setCh(0,c);touch()}"); write(pg)
session(MCU, SPI, 's1', change); a, b = rd(SPI), rd('s1.spi'); n = newest(b)
ok('the radio kept its settings block, valid', n is not None); ok('MIKA accepted and runs with every value', list(n[6:26]) == want['v']); ok('VOX and the recorder', list(n[122:125]) == [5, 4, 1]); ok('FM stations', b[0x3E8080:0x3E8098] == b'\xd5\x03WAMC      ' + b'\xf5\x03Rock 101  '); ok('MIKA kept every button', list(n[102:122]) == want['b'] and list(n[26:28]) == [1, 1]); ok('DTMF code', n[84:102].rstrip(b'\0') == b'12AB*#90')
ok('only the settings and the stations changed', b[0x1000:0x3E0000] == a[0x1000:0x3E0000] and b[0x3F2000:] == a[0x3F2000:])
session('s1.mcu', 's1.spi', 's2', again); ok('writing the same again changes nothing', rd('s2.spi')[0x1000:0x3F2000] == b[0x1000:0x3F2000])
if len(sys.argv) > 5 and os.environ.get('STOCK'): session(os.environ['STOCK'], SPI, 's3', stock); ok('no settings written', rd('s3.spi')[0x3F0000:] == a[0x3F0000:])
# channels and zones
def big(pg):
    read(pg); ok('room for 999', pg.evaluate('R.nch') == 999); want['n'] = pg.evaluate('all(R.nch,hasCh).length')
    pg.evaluate("()=>{const n={...newCh(),mode:'FM',rx:14652000,tx:14652000,perm:0,high:true,scan:true};for(const i of[2,511,512,700,998])setCh(i,{...n,name:'TEST '+(i+1),rx:14600000+i*500,tx:14600000+i*500});touch();draw()}")
    pg.click('nav >> text=Zones'); f = pg.locator('.set input'); f.nth(0).fill('Local'); f.nth(0).press('Tab'); f.nth(1).fill('3, 512-513, 999'); f.nth(1).press('Tab'); f.nth(3).fill('1-2 700-705'); f.nth(3).press('Tab'); pg.screenshot(path='zones.png')
    ok('zones on the page', pg.evaluate("[inZone(1),inZone(2)]".replace('inZone', 'zz')) == [[2, 511, 512, 998], [0, 1, 700]] if pg.evaluate("(()=>{window.zz=z=>all(R.nch,i=>hasCh(i)&&getCh(i).zone===z);return true})()") else False)
    f = pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"); ok('a saved file has all of it', pg.evaluate("f=>{const p=R.parse(new Uint8Array(f));return p.img.slice(0,33120).every((x,i)=>x===img[i]||i>=16000&&i<17024)}", f)); write(pg); pg.click('nav >> text=Channels')
def big2(pg): read(pg); ok('read back', pg.evaluate("[2,511,512,700,998].map(i=>getCh(i).name+getCh(i).zone).join()") == 'TEST 31,TEST 5121,TEST 5131,TEST 7012,TEST 9991' and pg.evaluate('all(R.nch,hasCh).length') == want['n'] + 5 and pg.evaluate("R.sets()[0].name") == 'Local'); write(pg)
session('s1.mcu', 's1.spi', 's4', big); c = rd('s4.spi'); ok("Radtel's lists and everything else unchanged", c[0x1000:0x3E0000] == b[0x1000:0x3E0000]); session('s4.mcu', 's4.spi', 's5', big2)
if os.environ.get('V5'):
    def five(pg): read(pg); ok('older MIKA: channels read', pg.evaluate('all(R.nch,hasCh).length') == want['n']); pg.evaluate("()=>{const c=getCh(0);setCh(600,c);touch()}"); pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=120000); ok('older MIKA: too many channels are refused', 'Install MIKA v0.6' in pg.inner_text('#dlg')); pg.click('dialog button.go'); pg.evaluate("()=>{R.delCh(600);const c=getCh(0);c.name='NEW';setCh(0,c);touch()}"); write(pg)
    session(os.environ['V5'], SPI, 's6', five); ok('older MIKA: written', rd('s6.spi')[0x8014:0x8017] == b'NEW')
print('failed:', bad); sys.exit(bad > 0)
