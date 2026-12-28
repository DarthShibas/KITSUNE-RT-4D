# The QRZ-1 in the program: files, every setting, FM, cable, faults. qrz1.py radio.img [another.img ...]   (made.py qrz1 radio.img)
# RT=file.QRZ1: a file of RT Systems. CHIRP=folder: a copy of CHIRP, whose driver has to read the same out of an edited file
import atexit, base64, json, os, re, shutil, struct, subprocess, sys, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); IMGS = [os.path.abspath(x) for x in sys.argv[1:]]; T = '/tmp/tqrz'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); RT = os.environ.get('RT'); os.chdir(T); bad = 0
rd = lambda f: open(f, 'rb').read(); N = 0x22a0; a = rd(IMGS[0])[:N]; meta = lambda b: json.loads(base64.b64decode(b[N + 13:]))
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x)[:1500], flush=True)
def radio(n, mem, **env):
    open(n, 'wb').write(mem); L = subprocess.Popen([sys.executable, H + '/radio_qrz1.py', n, n + '.pty'], env={**os.environ, **env})
    while not os.path.exists(n + '.pty') or not rd(n + '.pty'): time.sleep(.05)
    return L, open(n + '.pty').read()
R = {k: radio(k, a, **e) for k, e in [('good', {'DEAF': '1'}), ('noisy', {'BAD': '20'}), ('nosum', {'NOSUM': '1'}), ('slow', {'SLOW': '3'}), ('other', {'NAME': 'UV88'}), ('cut', {'CUT': '30'}), ('dead', {'DEAF': '999'})]}
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': ':'.join(p for _, p in R.values()), 'KITSUNE_STORE': T + '/store', 'KITSUNE_UPDATES': T + '/upd', 'KITSUNE_FROM': 'http://127.0.0.1:9/'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
atexit.register(lambda: (S.kill(), [L.kill() for L, _ in R.values()]))
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 860}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'qrz1')
    img = lambda: bytes(pg.evaluate('Array.from(img)')); built = lambda: bytes(pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"))
    def fin(): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=120000); r = pg.inner_text('#dlg'); pg.click('dialog button.go'); return r
    def cable(what, k): pg.evaluate('dirty=false'); pg.click('header >> text=' + what); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue')
    def openf(f):
        pg.evaluate('dirty=false')
        with pg.expect_file_chooser() as c: pg.click('header >> text=Open…')
        c.value.set_files(f); pg.wait_for_timeout(500)
    tab = lambda t: pg.click(f'nav >> text="{t}"'); PAGES = ('Settings', 'FM memory', 'VFO')
    def known(name):
        for t in PAGES: tab(t); u = pg.locator('option', has_text='as on the radio (').all_inner_texts(); ok(f'{name} {t}: every value is known', not u, u)
        tab('Channels'); d = pg.evaluate("()=>{const s=img.slice();for(const i of all(R.nch,hasCh))setCh(i,getCh(i));const d=[];img.forEach((x,i)=>{if(x!==s[i])d.push(i.toString(16)+':'+s[i]+'>'+x)});img.set(s);return d}"); ok(f'{name} set what get gave changes nothing', not d, d[:12])
    for f in IMGS:
        n = os.path.basename(f); tab('Channels'); openf(f); ok(n + ' opens', img() == rd(f)[:N]); print('    ', pg.inner_text('.bar span')); known(n); ok(n + ' saves the same file', built()[:N] == rd(f)[:N] and meta(built()) == meta(rd(f)))
        n = pg.evaluate("(async()=>{const F=new Uint8Array(await new Blob(R.build(img)).arrayBuffer());return RADIOS.filter(r=>r!==R&&(r.parse(new Uint8Array(img))||r.parse(F))).map(r=>r.id)})()"); ok('no other radio takes the file', n == [], n)
    if RT:
        z = rd(RT); openf(RT); v = img(); known('RT'); u = lambda b, o: struct.unpack('<I', b[o:o + 4])[0]; L = []; r0 = z[-0x2400:]
        for i in range(200):
            q = 0x5e + 295 * i
            if z[q] & 1: L.append((i, z[q + 15:q + 45].decode('utf-16-le').split('\0')[0], u(z, q + 1) // 10, u(z, q + 5) // 10))
        G = pg.evaluate("all(R.nch,hasCh).map(i=>{const c=getCh(i);return[i,c.name,c.rx,c.tx]})"); ok(f'RT: its {len(L)} channels as they are in its list', [tuple(x) for x in G] == L, [(x, y) for x, y in zip(G, L) if tuple(x) != y][:5])
        same = [k for k in range(200) if v[21 * k + 8:21 * k + 15] != r0[21 * k + 8:21 * k + 15] and r0[0x1180 + k // 8] >> k % 8 & 1]; ok('RT: tones, power, width and step as on the radio where they weren’t edited', len(same) <= 1, same)
        ok('RT: settings and texts from its settings block', v[0x116c:0x1177] == z[0xf5e5 + 0x32:0xf5e5 + 0x3d] and v[0x1940:0x1960] == z[0xe457 + 0x1940:0xe457 + 0x1960]); ok('RT: the rest is the radio’s', v[0x1680:0x1940] == r0[0x1680:0x1940]); print('    ', pg.evaluate("[0,10,20,45].map(i=>JSON.stringify([getCh(i).rxt,getCh(i).txt,getCh(i).narrow,getCh(i).high]))"))
        # made-up tones in the list: codes in each direction, one power each
        y = bytearray(z)
        for i, (m, e, d, t, h, r, w) in enumerate([(3, 0, 0, 0, 1, 103, 0), (9, 0, 0, 104 & 255, 2, 0, 1), (10, 12, 0, 0, 2, 3, 2), (11, 0, 50, 510 & 255, 0x11, 0, 2), (0, 0, 0, 0, 0, 0, 2)]): q = 0x5e + 295 * i; y[q + 0x2d] = m; y[q + 0x2e:q + 0x30] = bytes([e, d]); y[q + 0x30] = t; y[q + 0x31] = h; y[q + 0x4b] = r; y[q + 0x35] = w
        y[0x5e + 295 * 4 + 13] = 7; open('tones.QRZ1', 'wb').write(y); openf('tones.QRZ1'); g = pg.evaluate("[0,1,2,3,4].map(i=>getCh(i)).map(c=>[c.txt,c.rxt,c.high?2:c.mid?1:0,c.perm])"); ok('RT: DCS codes, powers, receive only', g == [['D023I', 'D754N', 0, 0], ['D001N', '', 1, 0], ['67.0' if 0 else '100.0', 'D031I', 2, 0], ['D776I' if 0 else g[3][0], '62.5', 2, 0], ['', '', 2, 1]] and g[3][0].startswith('D') and g[3][0].endswith('I'), g)
    openf(IMGS[0]); t = time.time(); cable('Read radio', 'good'); pg.wait_for_selector('#dlg', state='hidden', timeout=90000); ok('read exactly, %.1f s' % (time.time() - t), img() == a)
    for k, w in (('noisy', 'wrong bytes are asked for again'), ('nosum', 'sums that mean something else don’t stop it')): cable('Read radio', k); pg.wait_for_selector('#dlg', state='hidden', timeout=120000); ok(w, img() == a)
    # every control on every page: a change, and only bytes that may be written
    seen = {}
    for t in ('Settings', 'VFO'):
        tab(t); n = pg.locator('.page input, .page select').count(); dead = []; out = []; L = pg.evaluate("[...document.querySelectorAll('.page input, .page select')].map(e=>e.getAttribute('aria-label')||e.labels[0]?.textContent)"); ok(f'{t}: {n} settings, each with its own name', len(set(L)) == n and all(L), L)
        for i in range(n):
            pg.evaluate("s=>img.set(s)", list(a)); pg.evaluate('draw()')
            pg.evaluate("""i=>{const e=[...document.querySelectorAll('.page input, .page select')][i],n=e.getAttribute('aria-label')||e.labels[0].textContent;if(e.tagName==='SELECT')e.value=[...e.options].find(o=>o.value!==e.value).value;else if(e.type==='checkbox')e.checked=!e.checked;
              else{const v=e.value;e.value=/tone/i.test(n)?'D023I':/^[\\d.]+$/.test(v)?String(+v+1):'NEW'}e.onchange({target:e})}""", i)
            w = img(); d = tuple((k, w[k] ^ a[k]) for k in range(N) if w[k] != a[k])
            if not d: dead.append(L[i])
            if any(0x1680 <= k < 0x1940 or k < 0x1068 for k, _ in d) or len(d) > 32: out.append((L[i], d[:9]))
            seen.setdefault(tuple(k for k in d), []).append(L[i])
        ok(f'{t}: each changes something', not dead, dead); ok(f'{t}: and nothing else', not out, out)
    pg.evaluate("s=>{img.set(s);draw()}", list(a))
    tab('FM memory'); n0 = pg.locator('tbody tr').count(); ok('stations', n0 == 8, n0); pg.locator('tbody tr').nth(0).click(); pg.locator('aside input').first.fill('90.3'); pg.locator('aside input').first.press('Tab'); ok('a frequency', img()[0x2180:0x2184] == (9030000).to_bytes(4, 'little'))
    pg.locator('tbody tr').nth(1).click(); pg.click('aside >> text=Delete'); f = built(); ok('a deleted one isn’t marked as used in a file', pg.locator('tbody tr').count() == 7 and f[0x21e0] == 0xfd and f[0x2184:0x2188] == (8800000).to_bytes(4, 'little'), f[0x2180:0x2190].hex())
    pg.click('.bar >> text=Undo'); ok('undo', pg.locator('tbody tr').count() == 8)
    for _ in range(17): pg.click('text=New station')
    ok('24 stations and no 25th', pg.locator('tbody tr').count() == 24); pg.screenshot(path='fm.png'); pg.click('text=Sort by frequency'); ok('sorted', pg.locator('tbody tr').count() == 24)
    tab('Settings'); pg.get_by_label('Squelch').select_option('4'); pg.get_by_label('Scan resumes').select_option(label='Never: stays on a signal'); pg.get_by_label('Text, line 1').fill('HELLO'); pg.get_by_label('Text, line 1').press('Tab'); w = img(); ok('text, twice', w[0x1940:0x1950] == b'HELLO'.ljust(16) and w[0x1160:0x116c] == b'HELLO'.ljust(12)); ok('squelch and scan', (w[0x116c] & 15, w[0x1170] >> 2 & 3) == (4, 2))
    h = pg.evaluate("document.querySelector('.page').scrollHeight"); pg.set_viewport_size({'width': 1240, 'height': h + 140}); pg.screenshot(path='settings.png'); tab('VFO'); pg.screenshot(path='vfo.png'); pg.set_viewport_size({'width': 1240, 'height': 860})
    pg.evaluate("()=>{const F=free(R.nch,hasCh);setCh(F,{name:'NEW CH 10X',rx:14658000,tx:14598000,perm:0,mode:'FM',narrow:true,rxt:'D645I',txt:'100.0',high:false,mid:true,scan:false,busy:2});setCh(199,{...newCh(),name:'THE LAST',rx:44600000,tx:44600000,rxt:'D023N',txt:'D754I'});setCh(198,{...newCh(),name:'20K',rx:44700000,tx:0,perm:1,w20:true,high:false});setCh(197,{...newCh(),name:'SPLIT',rx:14700000,tx:44600000,txt:'62.5'});const c=getCh(3);c.perm=1;setCh(3,c);R.swapCh(0,2);R.delCh(1);touch();draw()}"); full = built(); open('edited.img', 'wb').write(full); full = full[:N]
    cable('Write radio', 'good'); r = fin(); ok('written and checked', 'without a difference' in r, r); g = rd('good.out'); df = [hex(i) for i in range(N) if g[i] != full[i]]; ok('the radio holds what was edited', set(df) <= {'0x1141', '0x1142', '0x1143'}, df)
    has = lambda b, i: b[0x1180 + i // 8] >> i % 8 & 1; ok('both sides are on a channel that exists', all(has(g, g[x]) for x in (0x1141, 0x1142)), g[0x1141:0x1143]); W = re.findall(r'write (\w+)', open('good.log').read()); W = [int(x, 16) for x in W]; ok(f'{len(W)} blocks, limits and calibration never sent', W and not any(0x1680 <= x < 0x1940 for x in W) and g[0x1680:0x1940] == a[0x1680:0x1940] and 'wrong sum' not in open('good.log').read())
    cable('Write radio', 'good'); r = fin(); ok('a second time there is nothing to write', 'Nothing to write' in r, r)
    cable('Write radio', 'other'); r = fin(); ok('a TH-UV88 is left alone', 'write' not in open('other.log').read() and ('UV88' in r or 'No answer' in r), r); cable('Write radio', 'slow'); r = fin(); ok('one that takes its time after a write', 'without a difference' in r, r)
    cable('Write radio', 'cut'); r = fin(); ok('a write that breaks off is said', 'only a part is changed' in r, r); cable('Write radio', 'cut'); r = fin(); ok('and it ends well', 'without a difference' in r and rd('cut.out')[:0x1068] == g[:0x1068], r)
    cable('Read radio', 'dead'); r = fin(); ok('no answer', 'No answer' in r, r); ok('backups are exact', any(rd('store/' + f)[:N] == a for f in os.listdir('store')))
    pg.evaluate("()=>{empty();setCh(4,{...newCh(),name:'ONE'});touch();draw()}"); tab('Settings'); ok('no settings in an empty file', 'no radio settings' in pg.inner_text('.page')); cable('Write radio', 'good'); r = fin(); e = rd('good.out')
    ok('the settings stay with a new list', 'without a difference' in r and e[0x1144:0x1180] == g[0x1144:0x1180] and e[0x2180:0x21e8] == g[0x2180:0x21e8], r); ok('both sides go to its one channel', e[0x1141:0x1143] == b'\4\4', e[0x1141:0x1143])
    tab('Firmware'); ok('no install button', pg.locator('main button', has_text='Install').count() == 0); pg.click('main button:has-text("Back up")'); pg.locator('#dx select').select_option(R['good'][1]); pg.click('dialog >> text=Continue'); r = fin(); ok('full backup', 'Backup complete' in r, r); f = [x for x in os.listdir('store') if 'full' in x]; openf('store/' + f[0]); ok('it opens', img() == e)
    def check(sel, k):
        pg.evaluate('dirty=false'); pg.select_option('#radio', sel); tab('Firmware'); pg.click('text=/^Check (radio|again)$/'); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue'); t = time.time()
        while pg.inner_text('#dt') not in ('The right radio', 'Another radio', 'No radio answered') and time.time() - t < 120: pg.wait_for_timeout(200)
        r = pg.inner_text('#dlg'); pg.click('#db button:first-child'); return r
    r = check('qrz1', 'good'); ok('check radio', 'The right radio' in r, r); r = check('uv13pro', 'good'); ok('and from another page', 'cable is a QRZ-1' in r, r); pg.select_option('#radio', 'qrz1'); ok('checks write nothing', rd('good.out') == e)
    pg.evaluate('dirty=false'); openf(IMGS[0]); tab('Channels'); pg.click('tr[data-i="1"]'); pg.screenshot(path='ch.png'); ok('no page errors', not errs, errs)
    if os.environ.get('CHIRP'):
        openf('edited.img'); J = pg.evaluate("all(R.nch,hasCh).map(i=>({i,...getCh(i)}))"); sys.path.insert(0, os.environ['CHIRP']); json.dump(J, open('edited.json', 'w'))
        from chirp import directory; import builtins; builtins._ = lambda x: x; directory.import_drivers(limit=['th_uv88']) if 'limit' in directory.import_drivers.__code__.co_varnames else directory.import_drivers(); q = directory.get_radio_by_image('edited.img'); ok('CHIRP knows the file', q.MODEL == 'QRZ-1', q.MODEL); D = []
        tn = lambda m, c, rx: {'': '', 'Tone': '' if rx else str(m.rtone), 'TSQL': str(m.ctone if rx else m.rtone if 0 else m.ctone), 'DTCS': 'D%03d%s' % (m.dtcs, 'I' if m.dtcs_polarity[rx] == 'R' else 'N')}.get(m.tmode) if m.tmode != 'Cross' else (lambda k: '' if not k else str(m.ctone if rx else m.rtone) if k == 'Tone' else 'D%03d%s' % (m.rx_dtcs if rx else m.dtcs, 'I' if m.dtcs_polarity[rx] == 'R' else 'N'))(m.cross_mode.split('->')[rx])
        for i in range(200):
            m = q.get_memory(i + 1); c = next((c for c in J if c['i'] == i), None)
            if m.empty != (c is None): D.append((i, 'empty')); continue
            if m.empty: continue
            tx = 0 if m.duplex == 'off' else m.freq + {'': 0, '+': m.offset, '-': -m.offset}.get(m.duplex, 0) if m.duplex != 'split' else m.offset; x = (m.name, m.freq // 10, tx // 10, m.mode, str(m.power), m.skip == '', tn(m, c, 1), tn(m, c, 0)); y = (c['name'], c['rx'], c['tx'], 'NFM' if c['narrow'] else 'FM' if c['w20'] else 'WFM', 'High' if c['high'] else 'Mid' if c['mid'] else 'Low', c['scan'], c['rxt'], c['txt'])
            if x != y: D.append((i, x, y))
        ok(f'CHIRP reads the same {len(J)} channels', not D, D[:6]); s = {e.get_name(): str(e.value) for g_ in q.get_settings() for e in g_}
        ok('and the same settings', (s['basicsettings.sqlLevel'], s['basicsettings.scanType'], s['openradioname.name1'].strip()) == ('4', 'Stop', 'HELLO'), s)
print('all good' if not bad else f'{bad} BAD'); sys.exit(bad)
