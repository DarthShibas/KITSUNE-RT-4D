# An RT-752 as it is with Radtel's firmware, two lists of 256 channels, over the cable: read, change, write, write again. loader752.py is the radio.
#   cable752.py FIXTURE752.py    (MIKA-RT-752, source/tools: a made-up memory)
import os, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); FX = os.path.abspath(sys.argv[1]); T = '/tmp/t752'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T); bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x), flush=True)
rd = lambda f: open(f, 'rb').read(); fw = next(C + '/firmware/' + f for f in os.listdir(C + '/firmware') if f.endswith('_RT-752.bin'))
subprocess.run([sys.executable, FX, 'm', 's', fw], check=True); was = rd('s'), rd('m')
L = subprocess.Popen([sys.executable, H + '/loader752.py', 's', 'm', C + '/radios/rt752.js', 'n'], stdout=open('log', 'w'))
while not os.path.exists('n') or not rd('n'): time.sleep(.1)
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': open('n').read(), 'KITSUNE_STORE': T + '/store', 'KITSUNE_UPDATES': T + '/u'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
try:
    with sync_playwright() as P:
        b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'rt752')
        def write():
            pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=120000); t = pg.inner_text('#dt'); pg.click('dialog button.go'); return t
        pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('tbody tr', timeout=60000); a = was[0]
        ok('read as it is on the radio', bytes(pg.evaluate('Array.from(img.slice(0,17408))')) == a[0x8000:0x9f40] + a[0xa000:0xbf40] + a[0x4000:0x4400] + a[0x9f40:0xa000] + a[0xbf40:0xc000])
        pg.evaluate("()=>{setCh(511,{...newCh(),name:'LAST ONE',rx:14658000,tx:14658000,txt:'100.0'});R.swapCh(2,505);touch();draw()}"); ok('moved behind channel 500', pg.evaluate('[hasCh(505),getCh(505).name,hasCh(2)]') == [True, 'AIR', False])
        ok('a file keeps the channels', pg.evaluate("(async()=>{const p=R.parse(new Uint8Array(await new Blob(R.build(img)).arrayBuffer()));return p.img.slice(0,32992).every((x,i)=>x===img[i])})()"))
        ok('written and checked', write() == 'Written and checked'); ok('once more: nothing to do', write() == 'Nothing to write')
        pg.evaluate("()=>{setCh(600,{...newCh(),name:'TOO FAR'});touch()}"); pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=/^OK$/', timeout=60000); ok('no room for channel 601 there: says so', 'has 512 channels' in pg.inner_text('#dlg'), pg.inner_text('#dlg'))
        ok('no errors on the page', not errs, errs); b.close()
    time.sleep(.3); L.kill(); s, m = rd('s.out'), rd('m.out') if os.path.exists('m.out') else was[1]
    ok('only the two lists changed', all(0x8000 <= i < 0x9f40 + 192 or 0xa000 <= i < 0xbf40 + 192 for i in range(len(s)) if s[i] != a[i])); ok('the program memory is as it was', m == was[1])
finally: S.kill(); L.kill()
sys.exit(bad > 0)
