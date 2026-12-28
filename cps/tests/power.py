# Low, Medium and High on every radio: written and read back, copied to the others, through a CSV file. power.py CPS_DIR
# The TD-M8S and the UV-5RX3 have two powers: there Medium is High, and isn't offered
import subprocess, os, sys
from playwright.sync_api import sync_playwright
C = os.path.abspath(sys.argv[1]); s = subprocess.Popen(['perl', 'server.pl'], cwd=C, env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_CHILD': '1'}, stdout=subprocess.PIPE, text=True); url = s.stdout.readline().strip(); bad = 0
def say(n, ok, x=''):
    global bad; bad += not ok; print('ok  ' if ok else 'FAIL', n, x)
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1300, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url)
    for r in pg.evaluate('RADIOS.map(r=>r.id)'):
        pg.select_option('#radio', r); pg.evaluate("()=>{img=R.blank();extra=null;prev=snap();for(let i=0;i<3;i++)setCh(i,{...newCh(),name:'P'+i,rx:44600000,tx:44600000,high:i===2,mid:i===1});touch();draw()}")
        L = pg.evaluate("[0,1,2].map(i=>getCh(i)).map(c=>[c.high,c.mid])"); two = pg.evaluate('!!R.noMid'); say(r + ' stores the three', L == [[False, False], [True, False] if two else [False, True], [True, False]], L)
        pg.click('nav >> text=Channels'); pg.click('tbody tr:nth-child(3)'); o = pg.evaluate("[...document.querySelectorAll('aside select')].map(e=>[...e.options].map(o=>o.text)).filter(l=>l.includes('Low'))"); say(r + ' offers them, once', o == [['High', 'Low'] if two else ['High', 'Medium', 'Low']], o)
        for v, w in () if two else (('1', [False, True]), ('0', [False, False]), ('2', [True, False])): e = pg.locator('aside select', has_text='Medium').first; e.select_option(v); g = pg.evaluate("(()=>{const c=getCh(2);return[c.high,c.mid]})()"); say(f'{r} sets {v}', g == w, g)
        c = pg.evaluate("['High','Medium','mid','Low','low',''].map(p=>{const c=csvChannel(k=>({name:'A',receive:'146.52',transmit:'146.52',mode:'FM',power:p})[k]||'');return c.high?2:c.mid?1:0})"); say(r + ' CSV', c == [2, 1, 1, 0, 0, 2], c)
        if 'Settings' in pg.locator('nav button').all_inner_texts(): t = pg.click('nav >> text=Settings') or pg.inner_text('main'); say(r + ' settings: no other power', 'User' not in t and 'Low power' not in t)
    pg.select_option('#radio', 'rt4d'); pg.evaluate("()=>{setCh(1,{...getCh(1),mode:'DMR',mid:true});touch();draw()}"); pg.click('nav >> text=Channels'); pg.click('tbody tr:nth-child(2)')
    say('DMR: two', pg.evaluate("[...document.querySelectorAll('aside select')].map(e=>[...e.options].map(o=>o.text)).filter(l=>l.includes('Low'))") == [['High', 'Low']]); print('errors', errs); b.close()
s.kill(); print('failed:', bad + len(errs))
