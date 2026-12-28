# "Check radio": every radio with its real firmware, in its emulator, against the Firmware page of every radio. Nothing may be written.
#   radiocheck.py EMU4D EMU890 EMU752 EMUK5 FIXTURE752.py EXAMPLE.img    (the UV60D's memory; the others start with empty or made-up ones. MIKA for
# the RT-890 stops at once without the first byte of the calibration.) ONLY=rt4d: one radio on the cable
import subprocess, os, sys, time, shutil
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); A = [os.path.abspath(x) for x in sys.argv[1:]]; T = '/tmp/rcheck'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T); bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x), flush=True)
fw = {r: next(C + '/firmware/' + f for f in os.listdir(C + '/firmware') if f.endswith(e)) for r, e in (('rt4d', '_RT-4D.bin'), ('rt890', '_RT-890.bin'), ('rt752', '_RT-752.bin'), ('uv60d', '_UV60D.bin'))}
rd = lambda f: open(f, 'rb').read()
open('4d0.bin', 'wb').write(b'\xff' * (16 << 20)); subprocess.run([A[0], fw['rt4d'], '4d0.bin'], input='run 70000\nsavesf 4d.bin\n', text=True, stdout=subprocess.DEVNULL, check=True)	# its first start takes a while
open('890.bin', 'wb').write(b'\xff' * 0x3bf000 + b'\x9a' + b'\xff' * 0x40fff); subprocess.run([sys.executable, A[4], 'mcu.bin', '752.bin', fw['rt752']], check=True)
EMU = {'rt4d': ([A[0], fw['rt4d'], T + '/4d.bin'], 'run 14000\nsavesf before.bin\npty\nstat\nsavesf out.bin\n'), 'rt890': ([A[1], fw['rt890'], T + '/890.bin'], 'run 7000\nsavesf before.bin\nidle 14\npty\nstat\nsavesf out.bin\nsavefl fl.bin\n'),
       'rt752': ([A[2], T + '/mcu.bin', T + '/752.bin'], 'adc 8 3050\npins 1\nrun 5000\nsave m0.bin before.bin\npty\nrun 200\nstat\nsave m.bin out.bin\n'), 'uv60d': ([A[3], T + '/k5.bin', A[5]], 'run 4000\nsave before.bin\npty 45\nstat\nsave out.bin\n')}
NAME = {'rt4d': 'RT-4D', 'rt890': 'RT-890', 'rt752': 'RT-752', 'uv60d': 'UV60D'}
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page(); s = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_UPDATES': T + '/u'}, stdout=subprocess.PIPE, text=True); g.goto(s.stdout.readline().strip()); g.wait_for_timeout(500)
    raw = g.evaluate("""a=>{const n=a.length,K='4722c0525d574894b16060db6fe34c7cd84ad68b30ec25e04cd9007fbfe35405e93a976bb06e0cfbb11ae2c9c15647e9baf142b6675f0f96f7c93c841b26e14e3b6f66e6a06ab0bfc6a5703aba189e271a535b71b1941e18f2d6810222fd5a2891dbba5d64c6fe86839c501c730311d6af30f42c77b27dbb3f29285722d6928b'.match(/../g).map(x=>parseInt(x,16));const f=a.slice(0,n-2).map((x,i)=>x^K[i&127]);return f.slice(0,0x2000).concat(f.slice(0x2010))}""", list(rd(fw['uv60d']))); open('k5.bin', 'wb').write(bytes(raw)); s.kill(); g.close()
    for real in (os.environ.get('ONLY') or 'rt4d rt890 rt752 uv60d').split():
        for sel in EMU:
            d = f'{T}/{real}-{sel}'; os.makedirs(d); cmd, script = EMU[real]; e = subprocess.Popen(cmd, cwd=d, stdin=subprocess.PIPE, stdout=open(d + '/log', 'w'), text=True); e.stdin.write(script); e.stdin.close()
            while not os.path.exists(d + '/pty.name') or not rd(d + '/pty.name'): time.sleep(.1)
            time.sleep(.3); s = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': open(d + '/pty.name').read(), 'KITSUNE_UPDATES': T + '/u'}, stdout=subprocess.PIPE, text=True); url = s.stdout.readline().strip()
            pg = b.new_page(viewport={'width': 1240, 'height': 1000}); errs = []; pg.on('pageerror', lambda x: errs.append(str(x))); pg.goto(url); pg.select_option('#radio', sel); pg.click('nav >> text=Firmware')
            t0 = time.time(); own = real == sel
            # on its own page with the Check button, on another one with Install, which has to stop
            if own: pg.click('text=/^Check radio$/')
            else: pg.click('.page button:has-text("Install MIKA"), .page button:has-text("Install KITSUNE")')
            pg.wait_for_selector('dialog >> text=Continue'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=/^(OK|Cancel|Go to .*|Try again)$/ >> nth=0'); 
            pg.wait_for_function("()=>/^(The right radio|Another radio|No radio answered|The radio is in its|Check the radio didn)/.test(document.querySelector('#dt').textContent)||!document.querySelector('#dlg').open", timeout=60000); t = pg.inner_text('#dlg'); dt = time.time() - t0
            if own: ok(f'{NAME[real]} on its own page ({dt:.1f}s): ' + t.split('\n')[1], 'The right radio' in t and NAME[real] in t, t); pg.click('dialog button.go'); ok('   the page says so', '✓' in pg.inner_text('#fwsaw')); c = pg.inner_text('.fwc'); ok('   its version: ' + ('told by the radio, and the newest' if real in ('uv60d', 'rt752') else 'this radio can’t tell it, so it is still asked for'), ('is up to date' in c) == (real in ('uv60d', 'rt752')) and ('newest version' in t) == (real in ('uv60d', 'rt752')) and ('can’t tell its version' in t) == (real in ('rt4d', 'rt890')), (c, t)); pg.screenshot(path=f'{T}/{real}.png')
            else: ok(f'{NAME[real]} on the {NAME[sel]} page ({dt:.1f}s): stopped', 'Another radio' in t and f'cable is a' in t and f' {NAME[real]}. This page is for the {NAME[sel]}' in t, t); pg.click('dialog button.go'); ok('   goes to the right page', pg.input_value('#radio') == real)
            ok('   no page errors', not errs, errs); pg.close(); e.wait(); s.kill(); L = open(d + '/log').read(); o = d + '/before.bin'
            if os.path.exists(o): ok('   nothing written to the radio', rd(o) == rd(d + '/out.bin'), sum(x != y for x, y in zip(rd(o), rd(d + '/out.bin'))))
            if 'FAULT' in L: ok('   no fault in the firmware', False, L[-400:])
    b.close()
print('failed:', bad); sys.exit(bad > 0)
