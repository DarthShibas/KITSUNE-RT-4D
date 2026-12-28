# What every MIKA and KITSUNE radio must have the same, checked against the real firmware behind an emulated cable:
# the standard buttons, 40 FM stations with names, the pages and the names of the settings. Then changes go to the radio and back.
#   same.py rt4d EMU FW FLASH | rt890 EMU FW FLASH | uv60d EMU KITSUNE.bin MEMORY | rt752 EMU FW MEMORY (after MIKA's first start)
import subprocess, os, sys, time, shutil, re
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); K, A = sys.argv[1], [os.path.abspath(x) for x in sys.argv[2:]]
T = '/tmp/same-' + K; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T); rd = lambda f: open(f, 'rb').read(); bad = 0
def ok(t, c, more=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else more, flush=True)
if K == 'rt752': subprocess.run([sys.executable, H + '/mcu752.py', A[1], 'mcu.bin'], check=True); A[1] = T + '/mcu.bin'
if 1:
    shutil.copy(A[2], 'mem'); S2 = {'rt4d': ('run 14000\npty 60\nrun 14000\nshot after.ppm\nkey * 80 3000\nshot star.ppm\nkey EXIT 80 1500\nkey # 80 1500\nshot hash.ppm\nkey EXIT 80 900\npty\nrun 14000\nstat\nsavesf out.bin\n'), 'rt890': ('run 7000\npty\nrun 7000\nshot after.ppm\nkey * 200 1500\nshot star.ppm\nkey EXIT 80 1500\nkey # 200 1500\nshot hash.ppm\nkey EXIT 80 900\npty\nrun 5000\nstat\nsavesf out.bin\n'), 'rt752': ('adc 8 3050\npins 1\nrun 5000\npty\nrun 6000\nshot after.ppm\npty\nrun 4000\nstat\nsave m.bin out.bin\n'), 'uv60d': ('run 4000\npty 45\nrun 6000\nshot after.ppm\npty 45\nrun 3000\nstat\nsave out.bin\n')}[K]
    L = subprocess.Popen([*A[:2], 'mem'], stdin=subprocess.PIPE, stdout=open('emu.log', 'w'), text=True); L.stdin.write(S2); L.stdin.close()
def port():
    while not os.path.exists('pty.name') or not rd('pty.name'): time.sleep(.1)
    time.sleep(.5); return open('pty.name').read()
def serve(): 
    s = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': port(), 'KITSUNE_STORE': T + '/store'}, stdout=subprocess.PIPE, text=True); return s, s.stdout.readline().strip()
S, url = serve()
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
    def page(u): 
        g = b.new_page(viewport={'width': 1240, 'height': 900}); g.on('pageerror', lambda e: errs.append(str(e))); g.goto(u); g.select_option('#radio', K); return g
    def fin(): pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=400000); r = pg.inner_text('#dlg'); pg.click('dialog button.go'); return r
    def read():
        pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); t = time.time()
        while True:
            pg.wait_for_timeout(300); d = pg.inner_text('#dlg') if pg.evaluate("document.querySelector('#dlg').open") else ''
            if not d: break
            assert 'Close' not in d.split('\n')[-1] and '\nOK' not in d and time.time() - t < 400, d
        pg.wait_for_selector('tbody tr', timeout=9000)
    img = lambda: bytes(pg.evaluate('Array.from(img)'))
    pg = page(url); read(); was = img(); tabs = pg.locator('nav button, nav [role=tab]').all_inner_texts(); print(tabs)
    i = [tabs.index(x) for x in ('FM memory', 'Settings', 'Buttons')]; ok('FM memory, Settings, Buttons, in this order', i == sorted(i))
    pg.click('nav >> text=Buttons'); print(pg.locator('.set fieldset').first.inner_text().replace('\n', ' | ')[:700] if 0 else pg.evaluate("[...document.querySelectorAll('.set fieldset')[0].children].slice(3).map(e=>e.tagName==='SELECT'?e.selectedOptions[0].textContent:e.textContent).reduce((r,x,i)=>r+(i%3?' / ':'\\n   ')+x,'')"))
    pg.screenshot(path='buttons.png'); pg.click('text=Standard buttons'); now = img(); ok('the radio came with the standard buttons', now == was, [(hex(k), was[k], now[k]) for k in range(len(was)) if was[k] != now[k]][:20])
    pg.click('nav >> text=Settings'); h = pg.evaluate("document.querySelector('.page').scrollHeight"); pg.set_viewport_size({'width': 1240, 'height': h + 140}); pg.screenshot(path='settings.png'); pg.set_viewport_size({'width': 1240, 'height': 900})
    t = pg.locator('.set label').all_inner_texts(); hd = pg.locator('.set h2').all_inner_texts(); print(hd); print(t)
    for x in ('Squelch', *(['Frequency step'] if K != 'uv60d' else []), 'Scan resumes', 'Dual watch', 'Time limit', 'Microphone', 'Channels show' if K != 'rt890' else 'Key beep'): ok('setting: ' + x, any(y == x or y.startswith(x + ' (') for y in t))
    ok('no setting is unknown to the page', all(x == 'Other (255)' for x in pg.locator('.set option', has_text='Other (').all_inner_texts()) and pg.locator('text=needs a newer').count() == 0, pg.locator('.set option', has_text='Other (').all_inner_texts())
    # another squelch, another side key, and 40 stations
    sq = pg.locator('.set select').first if K != 'rt4d' else pg.get_by_label('Squelch', exact=True); q = '7' if sq.input_value() != '7' else '5'; sq.select_option(q)
    lamp = pg.locator('.set label', has_text='Scan lamp'); box = pg.get_by_label(lamp.inner_text()); ok('the lamp flashes while scanning, as standard', box.is_checked()); box.uncheck()
    pg.click('nav >> text=Buttons'); f = pg.locator('.set fieldset select').nth(2); w = f.evaluate("e=>[...e.options].find(o=>o.textContent==='Scan').value"); f.select_option(w)
    if K in ('rt4d', 'rt890'):  # * pressed: weather; # pressed: spectrum
        r = pg.locator('.set fieldset').first; nx = lambda t: r.locator('span', has_text=re.compile('^' + re.escape(t) + '$')).locator('xpath=following-sibling::select[1]')
        for t, v in (('*', 'Weather'), ('#', 'Spectrum')): nx(t).select_option(label=v)
    pg.click('nav >> text=FM memory'); n = pg.locator('tbody tr').count()
    while n < 40 and pg.locator('dialog[open]').count() == 0: pg.click('text=New station'); m = pg.locator('tbody tr').count(); assert m == n + 1, m; n = m
    pg.click('text=New station'); pg.wait_for_timeout(100); ok('40 stations, and no 41st', pg.locator('tbody tr').count() == 40)
    pg.locator('tbody tr').nth(39).click(); g = lambda k: pg.locator('aside fieldset input').nth(k); g(0).fill('WAMC'); g(0).press('Tab'); g(1).fill('90.3'); g(1).press('Tab'); pg.screenshot(path='fm.png')
    want = img(); fl = pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"); ok('a saved file keeps everything', pg.evaluate("f=>{const p=R.parse(new Uint8Array(f));return p.img.length===img.length&&p.img.every((x,i)=>x===img[i]||R.id==='rt752'&&(i===33268||i===33269))}", fl))	# the RT-752's checksum is made when it is saved
    os.remove('pty.name')
    pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); r = fin(); ok('written, read back the same', 'without a difference' in r, r); print(r.replace('\n', ' | '))
    ok('no page errors', not errs, errs); S.kill(); pg.evaluate('dirty=false'); pg.close(); S, url = serve(); pg = page(url); read(); got = img()
    df = [(hex(k), want[k], got[k]) for k in range(len(want)) if want[k] != got[k]]; ok('after a restart the radio still has all of it', K == 'rt4d' and all(int(x[0], 16) < 0x43500 for x in df) or len(df) < 12, df[:30]); print('differs:', len(df), df[:12])
    pg.click('nav >> text=Settings'); ok('the scan lamp stays off', not pg.get_by_label(pg.locator('.set label', has_text='Scan lamp').inner_text()).is_checked())
    pg.click('nav >> text=FM memory'); ok('station 40', pg.locator('tbody tr').nth(39).inner_text().split('\t') == ['40', 'WAMC', '90.3']); ok('no page errors', not errs, errs); pg.evaluate('dirty=false'); b.close()
S.kill()
L.wait(); print(open('emu.log').read()[-300:])
print('failed:', bad); sys.exit(bad > 0)
