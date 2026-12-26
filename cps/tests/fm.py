# The FM memory page. RT-752 with loader752.py as the radio: fm.py rt752 spi4m.bin mcu128k.bin; the pages of the other radios: fm.py pages [uv60d.img rt890.img]
import subprocess, os, sys, time, shutil
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); T = '/tmp/tfm'; A = [os.path.abspath(x) for x in sys.argv[2:]]; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T)
rd = lambda f: open(f, 'rb').read(); bad = 0; L = None; port = ''
def ok(t, c): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, flush=True)
if sys.argv[1] == 'rt752':
    shutil.copy(A[0], 's'); shutil.copy(A[1], 'm'); L = subprocess.Popen([sys.executable, H + '/loader752.py', 's', 'm', C + '/radios/rt752.js', 'n'], stdout=subprocess.DEVNULL)
    while not os.path.exists('n') or not rd('n'): time.sleep(.1)
    port = open('n').read()
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': port, 'KITSUNE_STORE': T + '/store'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
FILE = "f=>{const p=R.parse(new Uint8Array(f));return p.img.length===img.length&&p.img.every((x,i)=>x===img[i])}"
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 760}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url)
    def fin(): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=60000); r = pg.inner_text('#dlg'); pg.click('dialog button.go'); return r
    def read(): pg.evaluate('()=>{dirty=false}'); pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); pg.wait_for_timeout(500); pg.wait_for_selector('dialog', state='hidden', timeout=60000); pg.wait_for_selector('.bar', timeout=9000)
    rows = lambda: [x.split('\t') for x in pg.locator('tbody').inner_text().split('\n') if x.strip()]
    def stations(tag):
        pg.click('nav >> text=FM memory'); n = len(rows())
        for nm, mhz in (('Rock 101', '101.3'), ('WAMC', '90.3')):
            pg.click('text=New station'); g = lambda k: pg.locator('aside fieldset input').nth(k); g(0).fill(nm); g(0).press('Tab')
            g(1).fill('120'); g(1).press('Tab'); ok(tag + ': out of range is refused', 'bad' in (g(1).get_attribute('class') or '')); g(1).fill(mhz); g(1).press('Tab')
        pg.click('text=Sort by frequency'); r = [x[1:] for x in rows()]; ok(tag + ': two more, sorted', len(r) == n + 2 and ['WAMC', '90.3'] in r and ['Rock 101', '101.3'] in r and [float(x[1]) for x in r] == sorted(float(x[1]) for x in r))
        pg.locator('tbody tr').first.click(); pg.wait_for_timeout(100); pg.screenshot(path=f'/tmp/fm-{tag}.png')
        pg.click('text=Delete'); ok(tag + ': one deleted', len(rows()) == n + 1); pg.click('text=New station'); g(0).fill('Again'); g(0).press('Tab')
        f = pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"); ok(tag + ': a saved file keeps them', pg.evaluate(FILE, f)); return rows()
    if sys.argv[1] == 'rt752':
        pg.select_option('#radio', 'rt752'); read(); r = stations('rt752')
        pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); t = fin(); ok('written and checked', 'without a difference' in t and 'FM stations' in t); read(); pg.click('nav >> text=FM memory'); ok('read back the same', rows() == r); print(r)
        pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); ok('nothing left to write', 'Nothing to write' in fin())
    else:
        for id, f in (('uv60d', 0), ('rt890', 1)):
            pg.select_option('#radio', id); d = list(rd(A[f])) if len(A) > f else None
            pg.evaluate("d=>{const p=d?R.parse(new Uint8Array(d)):{img:R.blank()};img=p.img;extra=p.extra;dirty=false;draw()}", d); stations(id); pg.evaluate("()=>{dirty=false;img=null;keep();draw()}")
    ok('no page errors', not errs)
S.kill(); L and L.kill()
if L: a, s = rd(A[0]), rd('s.out'); print('changed:', sorted({hex(i & ~4095) for i in range(len(a)) if a[i] != s[i]}))
print('failed:', bad); sys.exit(bad > 0)
