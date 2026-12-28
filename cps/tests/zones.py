# Zones against the real firmware: the zone the radio starts in, chosen on the Settings page, and on the RT-752 two zones for a channel.
#   zones.py rt4d EMU4D FIRMWARE.bin | rt752 EMU752 FIRMWARE.bin FIXTURE752.py      (needs KITSUNE v2.26, MIKA v2.7. Made-up memories; EMU4D built with -DHZ=144000000ull)
import os, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(H); K, A = sys.argv[1], [os.path.abspath(x) for x in sys.argv[2:]]; T = '/tmp/zones-' + K; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); os.chdir(T); bad = 0; rd = lambda f: open(f, 'rb').read(); errs = []
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else x, flush=True)
if K == 'rt4d':
    subprocess.run([sys.executable, H + '/made.py', 'rt4d', 'new'], check=True); shutil.copy(A[1], 'fw')
    run = lambda mem, script: subprocess.Popen([A[0], 'fw', mem], stdin=subprocess.PIPE, stdout=open('emu.log', 'a'), text=True); boot, end = 'run 14000\n', 'savesf after.bin\nstat\n'
else:
    subprocess.run([sys.executable, A[2], 'fw', 'new', A[1]], check=True)
    run = lambda mem, script: subprocess.Popen([A[0], 'fw', mem], stdin=subprocess.PIPE, stdout=open('emu.log', 'a'), text=True); boot, end = 'adc 8 3050\nbk 1\npins 2\nrun 3500\nidle 4\n', 'save x after.bin\nstat\n'
def radio(mem, script): p = run(mem, script); p.stdin.write(boot + script + end); p.stdin.close(); return p
radio('new', 'run 60000\n' if K == 'rt4d' else 'run 5000\n').wait(); shutil.copy('after.bin', 'mem')	# its first start
def session(work, shot):
    if os.path.exists('pty.name'): os.remove('pty.name')
    p = radio('mem', 'pty 60\nrun %d\nshot %s.ppm\n' % (45000 if K == 'rt4d' else 6000, shot))
    while not os.path.exists('pty.name') or not rd('pty.name'): time.sleep(.1)
    time.sleep(.5); s = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': open('pty.name').read(), 'KITSUNE_STORE': T + '/store', 'KITSUNE_UPDATES': T + '/u'}, stdout=subprocess.PIPE, text=True); url = s.stdout.readline().strip()
    try:
        with sync_playwright() as P:
            b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page(viewport={'width': 1240, 'height': 900}); g.on('pageerror', lambda e: errs.append(str(e))); g.goto(url); g.select_option('#radio', K)
            g.click('header >> text=Read radio'); g.click('dialog >> text=Continue'); t = time.time()
            while g.evaluate("document.querySelector('#dlg').open||!document.querySelector('tbody tr')"): g.wait_for_timeout(300); assert time.time() - t < 400, g.inner_text('#dlg')
            work(g); g.evaluate('dirty=false;keep()'); b.close()
        p.wait(400)
    finally: s.kill(); p.kill()
    shutil.copy('after.bin', 'mem')
def write(g): g.click('header >> text=Write radio'); g.click('dialog >> text=Continue'); g.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=400000); r = g.inner_text('#dlg'); g.click('dialog button.go'); ok('written, read back the same', 'without a difference' in r, r)
def zone(g): g.click('nav >> text=Settings'); return g.get_by_label('Zone', exact=True) if K == 'rt4d' else g.locator('.set label:has-text("Zone") + select').first
said = lambda g: zone(g).evaluate('e=>e.selectedOptions[0].textContent')
# The list SHTF 200 as the page Add channels makes it, for this radio
LIST = [l.split('|')[0].split(' ', 5)[1:] for l in open(C + '/channels.txt', encoding='utf-8').read().split('SHTF 200', 1)[1].split('\nset ')[0].split('\n') if l.startswith('ch ')]
PUT = "L=>{const P=[];let no=0;for(const[rx,tx,m,t,name]of L){const c=takes({...newCh(),name:name.slice(0,R.nameLen),rx:hz(rx),tx:m==='AM'||!+tx?0:hz(tx),mode:m==='NFM'?'FM':m,narrow:m==='NFM',txt:t==='-'?'':t,perm:m==='AM'||!+tx?1:0});if(typeof c==='string'){no++;continue}const s=free(R.nch,hasCh);setCh(s,c);P.push(s)}window.shtf=P;return[P.length,no]}"
MANY = "(n,at,z)=>{const P=[];for(let i=0;i<n;i++){const s=free(R.nch,hasCh);setCh(s,{...newCh(),name:z+' '+(i+1),rx:at+i*500,tx:at+i*500,mode:'FM',scan:true});P.push(s)}return P}"
if K == 'rt4d':
    def first(g):
        g.evaluate("(()=>{const many=%s;R.picker('Second').done(many(3,14500000,'S'));})()" % MANY); ok('the radio takes all 200 of SHTF 200', g.evaluate(PUT, LIST) == [200, 0]); g.evaluate("R.picker('SHTF').done(shtf);touch();draw()")
        ok('the zones are in the choice', zone(g).locator('option').all_inner_texts() == ['All Channels', 'Local', 'Second', 'SHTF'], zone(g).locator('option').all_inner_texts()); zone(g).select_option(label='SHTF'); g.screenshot(path='set.png'); write(g)
    def second(g):
        ok('the radio is in SHTF', said(g) == 'SHTF', said(g)); g.click('nav >> text=Zones'); g.locator('tbody tr', has_text='Local').click(); g.click('text=Delete zone'); ok('a zone before it is deleted: still SHTF', said(g) == 'SHTF', said(g)); write(g)
    def third(g):
        ok('and on the radio', said(g) == 'SHTF', said(g)); ok('200 channels', g.evaluate("R.sets().find(z=>z.name==='SHTF').m.length") == 200)
        g.click('nav >> text=Zones'); g.locator('tbody tr', has_text='SHTF').click(); g.click('text=Delete zone'); ok('the zone itself is deleted: All Channels', said(g) == 'All Channels', said(g)); g.evaluate('undo()'); ok('Undo brings both back', said(g) == 'SHTF', said(g))
        ok('its last channel is deleted: All Channels', g.evaluate("(()=>{const z=R.sets().find(z=>z.name==='Second').m,s=R.sets().find(z=>z.name==='SHTF').m;for(const i of s)R.delCh(i);touch();return R.sets().length})()") >= 1 and said(g) == 'All Channels', said(g))
else:
    def first(g):
        ok('the radio takes all 200 of SHTF 200', g.evaluate(PUT, LIST) == [200, 0]); ok('two zones are possible', g.evaluate("(()=>{const many=%s,L=many(3,14500000,'L'),X=shtf;pname(32992+8,12,'LOCAL',0);pname(32992+20,12,'SHTF',0);for(const i of L)setCh(i,{...getCh(i),zone:1});for(const i of X)setCh(i,{...getCh(i),zone:2});setCh(L[1],{...getCh(L[1]),zone2:2});touch();draw();return [getCh(L[1]).zone,getCh(L[1]).zone2]})()" % MANY) == [1, 2])
        zone(g).select_option(label='SHTF'); g.click('nav >> text=Zones'); f = g.locator('.set input'); f.nth(5).fill('5'); f.nth(5).press('Tab'); f.nth(7).fill('6'); f.nth(7).press('Tab')
        g.wait_for_timeout(200); g.screenshot(path='page.png'); print('  ', g.evaluate('[1,2,3,4].map(z=>all(R.nch,hasCh).filter(i=>getCh(i).zone===z||getCh(i).zone2===z).length)')); want['n'] = g.evaluate('R.sets().map(z=>[z.name,z.m])'); write(g)
    want = {}
    def second(g): ok('the radio is in SHTF', said(g) == 'SHTF', said(g)); ok('both zones of every channel are there', g.evaluate('R.sets().map(z=>[z.name,z.m])') == want['n'], g.evaluate('R.sets().map(z=>[z.name,z.m])'))
    def third(g):
        w = g.evaluate("(()=>{const old=img.slice();old[33120+41]=8;const i=all(R.nch,hasCh).find(i=>getCh(i).zone2),a=i<500?32*i:0,L=[],q=R.plan(old).map(t=>t.name);return [img[a+17]>15,q]})()"); ok('a radio with v2.6 would get one zone for each channel', w[0] and any('Channels' in x for x in w[1]), w)
session(first, 'one'); session(second, 'two'); session(third, 'three')
ok('no page errors', not errs, errs); log = open('emu.log').read(); ok('the firmware never crashed', 'FAULT' not in log and 'WATCHDOG' not in log); print('failed:', bad); sys.exit(bad > 0)
