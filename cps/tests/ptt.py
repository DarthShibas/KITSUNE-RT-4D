# The update mode with PTT, through the program's Install button. ptt.py rt890 EMU FW FLASH | rt752 EMU FW FLASH [normal]
# normal: the RT-752 is switched on without PTT and has to refuse the update (since MIKA v2.6)
# RT-890: MIKA takes the update itself. RT-752: MIKA hands over to the maker's loader; loader752.py stands in for it
import subprocess, os, sys, time, shutil, pty, tty, select, threading, struct
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); K, A = sys.argv[1], [os.path.abspath(x) for x in sys.argv[2:5]]; NORMAL = sys.argv[5:] == ['normal']
T = '/tmp/ptt-' + K; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T); rd = lambda f: open(f, 'rb').read(); bad = 0
def ok(t, c, more=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else more, flush=True)
def wait(f):
    while not os.path.exists(f) or not rd(f): time.sleep(.05)
    time.sleep(.3); return open(f).read()
new = rd([C + '/firmware/' + f for f in os.listdir(C + '/firmware') if K[2:] in f][0]); shutil.copy(A[2], 'mem'); env = dict(os.environ); L2 = None
if K == 'rt890':
    b = bytearray(b'\xff' * 5120); b[0:8] = struct.pack('<II', 0x20004000, 0x08000101); b[0x100:0x110] = struct.pack('<HHHHHHI', 0x4802, 0x6801, 0x468D, 0x6840, 0x4700, 0x46C0, 0x08001400); open('ldr', 'wb').write(b); env['LDR'] = 'ldr'
    fw = A[1]; S = 'pttd 1\nreset\nrun 1500\nshot mode.ppm\npttd 0\nrun 200\npty\nsavefl fl.bin\nrun 6000\nshot after.ppm\nstat\n'
else:
    subprocess.run([sys.executable, H + '/mcu752.py', A[1], 'mcu'], check=True); fw = 'mcu'; S = 'adc 8 3050\n' + ('run 6000\n' if NORMAL else 'matd 5 2 1\nrun 2500\nshot mode.ppm\nmatd 5 2 0\nrun 200\n') + 'idle 60\npty\nspeek 0 2\nstat\n'
E = subprocess.Popen([A[0], fw, 'mem'], stdin=subprocess.PIPE, stdout=open('emu.log', 'w'), text=True, env=env); E.stdin.write(S); E.stdin.close(); port = wait('pty.name')
if K == 'rt752':
    shutil.copy('mem', 's'); shutil.copy('mcu', 'm'); L2 = subprocess.Popen([sys.executable, H + '/loader752.py', 's', 'm', C + '/radios/rt752.js', 'l.name'], stdout=open('ldr.log', 'w')); op = lambda n: os.open(n, os.O_RDWR | os.O_NOCTTY)
    m, s = pty.openpty(); tty.setraw(s); mika, ldr = op(port), op(wait('l.name')); tty.setraw(mika); tty.setraw(ldr); port = os.ttyname(s); who = [mika]; state = {'sent': 0, 'at': 0, 'moved': 0}
    def relay():
        while True:
            for f in select.select([m, who[0]], [], [], .05)[0]:
                d = os.read(f, 4096)
                while select.select([f], [], [], .003)[0]: d += os.read(f, 4096)  # a packet in one piece: the stand-in goes by the gaps
                if f == m: os.write(who[0], d); state['sent'] += len(d); state['at'] = time.time()
                else: os.write(m, d); state['sent'] = 0
            if who[0] == mika and state['sent'] > 1000 and time.time() - state['at'] > 1: who[0] = ldr; state['sent'] = 0; state['moved'] += 1  # MIKA has restarted into the loader
    threading.Thread(target=relay, daemon=True).start()
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': port, 'KITSUNE_STORE': T + '/store'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 900}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', K); pg.click('nav >> text=Firmware'); pg.screenshot(path='fw.png')
    t = time.time(); pg.click('button:has-text("Install MIKA")'); pg.click('text=The radio doesn’t start…'); pg.click('dialog >> text=/^It is /'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=280000); r = pg.inner_text('#dlg'); print(r.replace('\n', ' | '), '%.0f s' % (time.time() - t)); ok('refused, and it says why', 'refuses the update' in r and 'hold PTT' in r, r) if NORMAL else ok('installed', 'isn’t' not in r and 'didn’t' not in r, r); ok('no page errors', not errs, errs); b.close()
S.kill()
if K == 'rt890': E.wait(); ok('the new firmware is on it, the loader untouched', rd('fl.bin')[0x1400:0x1400 + len(new)] == new and rd('fl.bin')[:0x1400] == rd('ldr'))
elif NORMAL: ok('nothing handed over', state['moved'] == 0); L2.kill(); E.kill()
else: time.sleep(1); ok('MIKA handed over once', state['moved'] == 1); ok('the new firmware is on it, the loader untouched', rd('m.out')[0x2000:] == new and rd('m.out')[:0x2000] == rd('mcu')[:0x2000]); L2.kill(); E.kill()
print('failed:', bad); sys.exit(bad > 0)
