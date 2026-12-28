# GMRS on every radio: the 30 channels are added and transmit, on the TD-M8S the first 22, which is all it has; other services stay receive only. gmrs.py CPS_DIR
import subprocess, os, sys
from playwright.sync_api import sync_playwright
C = os.path.abspath(sys.argv[1]); s = subprocess.Popen(['perl', 'server.pl'], cwd=C, env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_CHILD': '1'}, stdout=subprocess.PIPE, text=True); url = s.stdout.readline().strip(); bad = 0
import atexit; atexit.register(s.kill)
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1300, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url)
    for r in pg.evaluate('RADIOS.map(r=>r.id)'):
        pg.select_option('#radio', r); pg.evaluate("()=>{img=R.blank();extra=null;prev=snap();draw()}"); pg.click('nav >> text=Channels')
        G = lambda t: (pg.click('.bar button:text-is("GMRS…")', timeout=4000), pg.click(f'dialog button:has-text("{t}")', timeout=4000))
        G('Add channels'); pg.click('dialog button:text-is("Add")', timeout=4000); pg.wait_for_timeout(200)
        g = pg.evaluate("all(R.nch,hasCh).map(i=>getCh(i)).map(c=>[c.name,c.rx,c.tx,rxOnly(c),c.high,c.narrow])")
        N = min(30, pg.evaluate('R.nch')); ok = len(g) == N and not any(x[3] for x in g) and g[0][1:3] == [46256250, 46256250] and g[-1][1:3] == [46272500, 46772500 if N == 30 else 46272500] and g[-1][0] == (('GMRS 22R' if pg.evaluate('R.nameLen') > 7 else 'GMRS22R') if N == 30 else 'FRS 22') and not g[7][4]
        if pg.evaluate('!!R.fixed'):  # the FT5D has no receive only for a channel, so there is nothing to set
            bad += not ok; print('ok  ' if ok else 'FAIL', r, len(g), 'no receive only', '' if ok else g); continue
        # set to receive only, then let transmit again; another service stays receive only
        pg.evaluate("()=>{for(const i of all(R.nch,hasCh)){const c=getCh(i);c.perm=1;setCh(i,c)}touch();draw()}"); n1 = pg.evaluate("all(R.nch,hasCh).filter(i=>rxOnly(getCh(i))).length")
        G(' transmit'); n2 = pg.evaluate("all(R.nch,hasCh).filter(i=>rxOnly(getCh(i))).length")
        o = pg.evaluate("[[46056000,46556000],[15534000,15534000],[46257000,46257000],[14652000,14652000],[46270000,46770000]].map(([rx,tx])=>{const c={...newCh(),mode:'FM',rx,tx,perm:0};hamRule(c);return c.perm===1})")
        ok = ok and n1 == N and n2 == 0 and o == [True, True, True, False, False]; bad += not ok; print('ok  ' if ok else 'FAIL', r, len(g), n1, n2, o, '' if ok else g)
    print('errors', errs); b.close()
s.kill(); print('failed:', bad + len(errs))
