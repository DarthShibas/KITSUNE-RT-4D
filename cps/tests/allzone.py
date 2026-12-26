# RT-4D: "All channels" is there after every write, also with zones of one's own. allzone.py CPS_DIR
import subprocess, os, sys, atexit
from playwright.sync_api import sync_playwright
C = os.path.abspath(sys.argv[1]); s = subprocess.Popen(['perl', 'server.pl'], cwd=C, env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_CHILD': '1'}, stdout=subprocess.PIPE, text=True); atexit.register(s.kill); url = s.stdout.readline().strip(); bad = 0
def ok(t, c):
    global bad; bad += not c; print('ok  ' if c else 'FAIL', t)
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'rt4d')
    go = lambda n, zones: pg.evaluate("([n,Z])=>{img=R.blank();for(let i=0;i<n;i++)setCh(i,{...newCh(),name:'C'+(i+1),rx:14600000+i*500,tx:14600000+i*500,mode:'FM',scan:i%2===0});for(const[a,m]of Z)R.picker(a).done(m);R.plan(R.blank());R.plan(R.blank());return R.sets().map(z=>[z.name,z.m.length])}", [n, zones])
    ok('with a zone', sorted(go(10, [['Local', [1, 2]]])) == [['All channels', 10], ['Local', 2]])
    ok('few channels and no zones: the radio makes it by itself', go(10, []) == [])
    ok('more than 80 channels', go(90, []) == [['All channels', 90]])
    ok('more than one zone can hold', sorted(go(450, [['Local', [1]]])) == [['All channels', 200], ['All channels 2', 200], ['All channels 3', 50], ['Local', 1]])
    x = pg.evaluate("()=>{const c={...getCh(0),name:'NEW'};setCh(700,c);for(let i=0;i<300;i++)R.delCh(i);R.plan(R.blank());const S=R.sets().filter(z=>z.name.startsWith('All'));return[S.map(z=>z.m.length),S.flatMap(z=>z.m).includes(700),all(R.nch,hasCh).length]}")
    ok('follows changes', x == [[151], True, 151]); print('errors', errs); bad += len(errs); b.close()
print('failed:', bad)
