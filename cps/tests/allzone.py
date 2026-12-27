# RT-4D: the radio has All Channels by itself, so a write leaves out the zones of that name from CPS 2.46 and older, and only those. allzone.py CPS_DIR
import subprocess, os, sys, atexit
from playwright.sync_api import sync_playwright
C = os.path.abspath(sys.argv[1]); s = subprocess.Popen(['perl', 'server.pl'], cwd=C, env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_CHILD': '1'}, stdout=subprocess.PIPE, text=True); atexit.register(s.kill); url = s.stdout.readline().strip(); bad = 0
def ok(t, c):
    global bad; bad += not c; print('ok  ' if c else 'FAIL', t)
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'rt4d')
    go = lambda n, zones: pg.evaluate("([n,Z])=>{img=R.blank();for(let i=0;i<n;i++)setCh(i,{...newCh(),name:'C'+(i+1),rx:14600000+i*500,tx:14600000+i*500,mode:'FM',scan:i%2===0});for(const[a,m]of Z)R.picker(a).done(m);R.plan(R.blank());R.plan(R.blank());return R.sets().map(z=>[z.name,z.m.length])}", [n, zones])
    ok('with a zone', go(10, [['Local', [1, 2]]]) == [['Local', 2]])
    ok('no zones', go(450, []) == [])
    ok('the old ones go', go(450, [['Local', [1]], ['All channels', [1, 2]], ['All channels 2', [3]]]) == [['Local', 1]])
    ok('others stay', go(9, [['All channels W', [1]], ['All', [2]]]) == [['All channels W', 1], ['All', 1]])
    print('errors', errs); bad += len(errs); b.close()
print('failed:', bad)
