# Radio firmware without a new version of the program: release_firmware.py, the button on the Firmware page, and what can go wrong.
# With FIXTURE752.py (MIKA-RT-752, source/tools) also a whole install, with loader752.py as the radio: check, install.   fwfeed.py [FIXTURE752.py]
import functools, hashlib, http.server, os, re, shutil, subprocess, sys, threading, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = '/tmp/fwfeed'; shutil.rmtree(T, ignore_errors=True); A = [os.path.abspath(x) for x in sys.argv[1:]]; bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x), flush=True)
rd = lambda p: open(p, 'rb').read(); sha = lambda b: hashlib.sha256(b).hexdigest()
os.makedirs(T); shutil.copytree(ROOT + '/cps', T + '/app'); shutil.copytree(ROOT, T + '/repo', ignore=shutil.ignore_patterns('.git', 'source', 'images')); W = T + '/repo/update'; F = W + '/firmware/latest.txt'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
w = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=W)); threading.Thread(target=w.serve_forever, daemon=True).start()
def launch(ports=''):
    s = subprocess.Popen(['perl', T + '/app/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': ports, 'KITSUNE_UPDATES': T + '/Updates', 'KITSUNE_FROM': f'http://127.0.0.1:{w.server_port}', 'KITSUNE_STORE': T + '/bk', 'no_proxy': '127.0.0.1'}, stdout=subprocess.PIPE, text=True); return s, s.stdout.readline().strip()
bins = {r: next(ROOT + '/cps/firmware/' + f for f in os.listdir(ROOT + '/cps/firmware') if f.endswith(e)) for r, e in (('rt4d', '_RT-4D.bin'), ('rt890', '_RT-890.bin'), ('rt752', '_RT-752.bin'), ('uv60d', '_UV60D.bin'))}
def release(*a): return subprocess.run([sys.executable, T + '/repo/cps/release_firmware.py', *a], capture_output=True, text=True)
b9 = bytearray(rd(bins['rt890'])); b9[-1] ^= 1; new = T + '/MIKA_v9.9_RT-890.bin'; open(new, 'wb').write(b9)
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
    def page(u, r='rt890'): g = b.new_page(viewport={'width': 1240, 'height': 900}); g.on('pageerror', lambda e: errs.append(str(e))); g.goto(u); g.select_option('#radio', r); g.click('nav >> text=Firmware'); g.wait_for_timeout(2300); return g
    def dlg(g): g.wait_for_selector('#db button.go'); return g.inner_text('#dlg')
    s, u = launch(); p = page(u); h2 = lambda: p.locator('.page h2').nth(3).inner_text(); first = h2()
    p.click('text=Check for newer firmware'); ok('nothing newer: says so', 'is the newest for the RT-890' in dlg(p)); p.click('dialog button.go')
    # which firmware is on the radio itself: asked once, then remembered
    bar = lambda: p.inner_text('#fwbar') if p.is_visible('#fwbar') else ''; card = lambda: p.inner_text('.fwc'); opt = lambda r: p.locator(f'#radio option[value={r}]').inner_text(); now = first.split('Install ')[1]; v0 = now.split(' ')[1]; tab = lambda t: p.click(f'nav >> text={t}'); kept = lambda: open(T + '/Updates/radios.txt').read()
    ok('not known which one the radio has: the Firmware page says so, and where to look', f'Newest firmware: {now}' in card() and 'doesn’t know which version' in card() and 'start picture' in card() and not bar(), card()); tab('Channels'); ok('   the other pages ask', f'Newest firmware for the RT-890: {now}' in bar() and 'Does your radio have it already?' in bar() and opt('rt890') == 'Radtel RT-890', bar())
    p.click('#fwbar >> text=Not now'); ok('   Not now: gone', not bar()); p.select_option('#radio', 'rt4d'); ok('   other radios still ask', 'KITSUNE v' in bar()); p.select_option('#radio', 'uv5rx3'); ok('   nothing for a radio without firmware of ours', not bar()); tab('Firmware'); ok('   and no card there', p.locator('.fwc').count() == 0)
    p.reload(); p.wait_for_timeout(2300); p.select_option('#radio', 'rt890'); tab('Channels'); p.click(f'#fwbar >> text=Yes, it has {v0}'); ok('yes: gone, and remembered', not bar() and f'rt890 {now}\n' in kept()); p.select_option('#radio', 'rt4d'); p.select_option('#radio', 'rt890'); ok('   choosing the radio says that it is up to date', f'up to date, {now}' in p.inner_text('#say')); tab('Firmware'); ok('   the Firmware page too', '✓ Your RT-890 is up to date' in card() and now in card(), card())
    p.click('text=It has another version'); ok('   and it can be taken back', 'doesn’t know which version' in card() and 'rt890' not in kept()); p.click(f'text=My radio has {v0} already'); ok('   from there as well', 'is up to date' in card())
    for x in ('rt890 ' + 'x' * 99 + '\n', '../x y\n', 'rt890 a\nb'): p.evaluate("x=>api('/radios',x)", x)
    ok('   nothing odd is kept', kept() == f'radios 1\nrt890 {now}\n', kept())
    r = release('rt890', T + '/MIKA_v9.9_RT-4D.bin', 'x'); ok('the script refuses another radio’s file', r.returncode and "isn't for this radio" in r.stderr, r.stderr)
    r = release('rt890', new, 'Longer range', 'A `quieter` beep'); ok('the script releases it', r.returncode == 0, r.stderr); js = rd(T + '/repo/cps/radios/rt890.js').decode()
    ok('   the source of the program has it too', "name:'MIKA v9.9',file:'MIKA_v9.9_RT-890.bin'" in js and os.path.exists(T + '/repo/cps/firmware/MIKA_v9.9_RT-890.bin') and len([f for f in os.listdir(T + '/repo/cps/firmware') if f.endswith('.bin')]) == 4)
    ok('   the program version is the same', rd(T + '/repo/cps/index.html') == rd(ROOT + '/cps/index.html')); good = rd(F).decode(); ok('   the older file stays for a while', len([x for x in os.listdir(W + '/firmware') if x.endswith('_RT-890.bin')]) == 2, os.listdir(W + '/firmware'))
    p.close(); p = page(u); ok('the page sees it by itself', 'MIKA v9.9 is out for the RT-890' in p.inner_text('#fwis')); ok('   other radios stay as they are', p.evaluate("RADIOS.filter(r=>r.fwNew).map(r=>r.id).join()") == 'rt890'); p.screenshot(path='/tmp/fwfeed1.png')
    ok('an update: the menu of radios names it', opt('rt890') == 'Radtel RT-890: update to MIKA v9.9' and opt('rt752') == 'Radtel RT-752', opt('rt890')); ok('   the Firmware page starts with it and what is new', 'Update available: MIKA v9.9' in card() and f'Your RT-890 has {now}.' in card() and 'Longer range' in card() and 'Your channels and settings stay' in card(), card()); p.select_option('#radio', 'rt752'); tab('Channels'); p.select_option('#radio', 'rt890')
    ok('   the other pages say it as soon as the radio is chosen', 'Firmware update for your RT-890: MIKA v9.9' in bar() and f'Your radio has {now}.' in bar(), bar()); p.click('#fwbar >> text=Show the update'); ok('   and lead there', 'Update available' in card() and p.evaluate("$('.page').scrollTop") == 0)
    def attempt(t, want):
        p.click('.page button:has-text("Get MIKA v9.9")'); d = dlg(p)
        if 'Get MIKA v9.9' in d: p.click('dialog >> text=/^Get MIKA v9.9$/'); p.wait_for_selector('dialog >> text=finish'); d = p.inner_text('#dlg')
        ok(t, want in d and h2() == first, d); p.click('dialog button.go'); ok('   nothing kept', not os.path.exists(T + '/Updates/firmware/rt890.txt'))
    open(F, 'w').write(good.replace(sha(b9), '0' * 64)); attempt('a wrong checksum is thrown away', 'checksum')
    open(F, 'w').write(re.sub(r'(MIKA_v9.9_RT-890.bin \d+ \S+) \S+', r'\1 95.0', good)); attempt('firmware for a newer program: says so', 'needs KITSUNE CPS 95.0')
    open(F, 'w').write(good.replace('MIKA_v9.9_RT-890.bin', '../../x.bin')); p.click('.page button:has-text("Get MIKA v9.9")'); ok('a path is refused', 'Couldn’t reach' in dlg(p) or "Couldn't reach" in dlg(p), dlg(p)); p.click('dialog button.go')
    open(F, 'w').write(good.replace(sha(b9), '0' * 64)); p.click('text=Update the radio to MIKA v9.9…'); p.wait_for_selector('dialog >> text=finish'); ok('the big button: a wrong checksum stops it', 'checksum' in dlg(p)); p.click('dialog button.go'); p.wait_for_timeout(300); ok('   and nothing is installed', not p.evaluate("$('#dlg').open"))
    open(F, 'w').write(good); p.click('.page button:has-text("Get MIKA v9.9")'); d = dlg(p); ok('shows what is new', 'Longer range' in d and 'A quieter beep' in d and 'not changed until' in d, d); p.click('dialog >> text=/^Get MIKA v9.9$/'); p.wait_for_function("()=>!document.querySelector('#dlg').open", timeout=20000)
    ok('the page has it now', h2() == '4. Install MIKA v9.9' and 'New in MIKA v9.9:' in p.inner_text('.page') and 'Longer range' in p.inner_text('.page ul') and 'station list' not in p.inner_text('.page ul')); same = "async()=>[...new Uint8Array(await(await api('/firmware?f='+R.fw.file)).arrayBuffer())].reduce((h,x)=>(h*31+x)>>>0,7)"; hv = 7
    open(F, 'w').write(good.replace('Longer range', 'Confirmed on a real radio')); p.evaluate('fwLook()'); p.wait_for_timeout(600); ok('a corrected note for the same version shows', 'Confirmed on a real radio' in p.inner_text('.page ul') and 'Longer range' not in p.inner_text('.page ul') and h2() == '4. Install MIKA v9.9'); open(F, 'w').write(good)
    for x in b9: hv = (hv * 31 + x) & 0xffffffff
    ok('   and gives out that file', p.evaluate(same) == hv); ok('   the program itself is unchanged', subprocess.run(['diff', '-r', ROOT + '/cps', T + '/app']).returncode == 0)
    p.evaluate("api('/quit').catch(()=>{})"); s.wait(5); p.close(); s, u = launch(); p = page(u); ok('still there after closing and opening', h2() == '4. Install MIKA v9.9'); ok('   and so is what the radio has', 'Update available: MIKA v9.9' in card() and f'Your RT-890 has {now}.' in card(), card()); p.click('text=Update the radio to MIKA v9.9…'); p.wait_for_selector('dialog >> text=/^Cancel$/'); ok('   the big button goes on to the check of the radio', 'First a check that this is the right radio' in p.inner_text('#dlg')); p.click('dialog >> text=/^Cancel$/')
    with p.expect_file_chooser() as f: p.click('text=Install another .bin…')
    f.value.set_files(bins['rt4d']); d = dlg(p); ok('another radio’s file is named and refused', 'This is firmware for the RT-4D, not the RT-890' in d, d); p.click('dialog button.go')
    for a in bins:
        for r in bins: m = p.evaluate("async([a,r])=>{const o=RADIOS.find(x=>x.id===a);return RADIOS.find(x=>x.id===r).fw.check(new Uint8Array(await(await api('/firmware?f='+o.fw.file)).arrayBuffer()))}", [a, r]); ok(f'   {a} file on the {r} page', bool(m) == (a != r), m) if bool(m) != (a != r) else None
    ok('every radio’s own file is accepted, every other one refused', bad == 0)
    open(T + '/Updates/firmware/MIKA_v9.9_RT-890.bin', 'ab').write(b'x'); s.kill(); s.wait(); p.close(); s, u = launch(); p = page(u); ok('a damaged copy is not used', h2() == first, h2()); p.evaluate("api('/quit').catch(()=>{})"); s.wait(5); p.close()
    # a file from elsewhere: published or not
    s, u = launch(); p = page(u); ok('the script put the new version on the list of published files', sha(b9) + ' MIKA_v9.9_RT-890.bin' in rd(W + '/firmware/published.txt').decode() and rd(W + '/firmware/published.txt') == rd(T + '/repo/cps/firmware/published.txt'))
    def other(name, data):
        open(T + '/' + name, 'wb').write(data)
        with p.expect_file_chooser() as c: p.click('.page button:has-text("Install another .bin")')
        c.value.set_files(T + '/' + name); d = dlg(p); main = p.inner_text('#db button.go'); p.click('dialog >> text=/^(Cancel|OK)$/'); return d, main
    cur = rd(bins['rt890']); vv = os.path.basename(bins['rt890']).split('_')[1]; d, m = other('x.bin', cur); ok('a published file is known, whatever its name', f'✓ This is MIKA {vv} for the RT-890' in d and 'older' not in d and m == 'Go on', d)
    olds = [f for f in os.listdir(ROOT + '/update/firmware') if f.startswith('MIKA') and f.endswith('_RT-890.bin') and vv not in f]
    if olds: d, m = other('old.bin', rd(ROOT + '/update/firmware/' + olds[0])); ok('an older one too, and it says so', '✓ This is MIKA' in d and 'It is an older version' in d, d)
    d, m = other('MIKA_v9.9_RT-890.bin', bytes(b9)); ok('one newer than the program: known from GitHub', '✓ This is MIKA v9.9' in d, d)
    bx = bytearray(cur); bx[-2] ^= 1; d, m = other(f'MIKA_{vv}_RT-890.bin', bytes(bx)); ok('changed in one place: says so', 'not the same as any version' in d and 'Not one of ours' in d and m == 'Cancel', d)
    d, m = other('maker.bin', bytes(bx)); ok('other firmware: normal for the maker’s, no promise', 'normal for the maker' in d and 'can’t tell whether such a file is safe' in d and 'couldn’t be reached' not in d, d)
    os.rename(W + '/firmware/published.txt', T + '/pub'); d, m = other('maker.bin', bytes(bx)); ok('without internet: says that too', 'GitHub couldn’t be reached' in d, d); d, m = other('x.bin', cur); ok('   and published files are still known', '✓ This is MIKA' in d, d); os.rename(T + '/pub', W + '/firmware/published.txt')
    d, m = other('y.bin', rd(bins['rt752'])); ok('another radio’s file is still refused', 'This is firmware for the RT-752' in d and m == 'OK', d)
    for k in ('rt4d', 'uv60d'): d, m = other('y.bin', rd(bins[k])); ok(f'   {k} file: says for which radio it is', 'This is firmware for the ' + {'rt4d': 'RT-4D', 'uv60d': 'UV60D'}[k] in d, d)
    p.select_option('#radio', 'rt752'); p.click('nav >> text=Firmware'); bx = bytearray(rd(bins['rt752'])); bx[-900] ^= 1; d, m = other('z.bin', bytes(bx)); ok('a damaged RT-752 file is not taken for another radio’s', 'file is damaged' in d and 'This is firmware for' not in d and m == 'OK', d); p.select_option('#radio', 'rt890'); p.click('nav >> text=Firmware')
    with p.expect_file_chooser() as c: p.click('.page button:has-text("Install another .bin")')
    c.value.set_files(T + '/x.bin'); p.click('dialog >> text=/^Go on$/'); p.wait_for_timeout(300); ok('Go on leads to the check of the radio', 'First a check that this is the right radio' in p.inner_text('#dlg'), p.inner_text('#dlg')); p.keyboard.press('Escape'); p.evaluate("api('/quit').catch(()=>{})"); s.wait(5); p.close()
    if A:
        subprocess.run([sys.executable, A[0], T + '/mcu.bin', T + '/spi.bin', bins['rt752']], check=True); mcu = bytearray(rd(T + '/mcu.bin')); mcu[0x1fc10] ^= 0xff; mcu[0x1f000] ^= 0; open(T + '/mcu.bin', 'wb').write(mcu)	# something else than the released file
        e = subprocess.Popen([sys.executable, ROOT + '/cps/tests/loader752.py', T + '/spi.bin', T + '/mcu.bin', ROOT + '/cps/radios/rt752.js', T + '/pty.name'], stdout=open(T + '/log', 'w'))
        while not os.path.exists(T + '/pty.name') or not rd(T + '/pty.name'): time.sleep(.1)
        time.sleep(.3); n = open(T + '/pty.name').read(); s, u = launch(n); p = page(u, 'rt752'); p.click('.page button:has-text("Install MIKA")'); d = dlg(p); ok('Install asks for the check first', 'First a check that this is the right radio' in d, d)
        p.click('text=The radio doesn’t start…'); p.wait_for_timeout(200); d = dlg(p); ok('a radio that doesn’t start: look at the label', 'Look at the label' in d and 'Radtel RT-752 and nothing else' in d, d); p.click('dialog >> text=/^Cancel$/'); p.wait_for_timeout(200)
        p.click('.page button:has-text("Install MIKA")'); p.click('dialog >> text=Continue'); p.wait_for_selector('dialog >> text=/Have you made the full backup/', timeout=60000); ok('right radio: goes on to the install', 'Install MIKA' in dlg(p)); p.wait_for_timeout(1500); p.click('dialog >> text=Continue')
        p.wait_for_selector('dialog >> text=/^(Done|OK)$/', timeout=300000); d = p.inner_text('#dlg'); ok('installed', 'Installed' in d, d); p.click('dialog button.go'); ok('the next install checks again', p.evaluate('saw===null')); c = p.inner_text('.fwc'); ok('now the program knows that the radio is up to date', '✓ Your RT-752 is up to date' in c and p.evaluate('HAVE.rt752===R.fw.name'), c); time.sleep(1); s.kill(); e.kill(); f = rd(bins['rt752']); ok('the radio has exactly that firmware', rd(T + '/mcu.bin.out')[0x2000:0x2000 + len(f)] == f)
    ok('no page errors', not errs, errs); b.close()
s.kill(); w.shutdown(); print('failed:', bad); sys.exit(bad > 0)
