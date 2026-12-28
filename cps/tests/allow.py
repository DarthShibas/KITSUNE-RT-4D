# RT-752: receive only or receive and transmit for each channel, with the standard for channels nobody has chosen for. allow.py CPS_DIR
import subprocess, os, sys
from playwright.sync_api import sync_playwright
C = os.path.abspath(sys.argv[1]); s = subprocess.Popen(['perl', 'server.pl'], cwd=C, env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_CHILD': '1'}, stdout=subprocess.PIPE, text=True); url = s.stdout.readline().strip(); bad = 0
import atexit; atexit.register(s.kill)
def ok(t, c, x=''):
    global bad; bad += not c; print('ok  ' if c else 'FAIL', t, '' if c else x)
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1300, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'rt752')
    F = [14652000, 46255000, 44600000, 15157000, 46100000, 47500000, 16240000]
    # rev: the number the firmware leaves in its settings. 7 up to v2.4, 8 since v2.5, None: no settings, as in a file from CHIRP
    MK = "([F,rev])=>{img=R.blank();extra=null;F.forEach((f,i)=>{const c={...newCh(),name:'T'+i,mode:'FM',rx:f,tx:f,perm:0};setCh(i,c);const at=32*i;img[at+19]=255});if(rev!=null){const a=img.length-632;img.set([0x39,0x37,0x4b,0x4d],a);img[a+41]=rev;}prev=snap();draw();return F.map((f,i)=>getCh(i).perm)}"
    r = pg.evaluate(MK, [F, 8]); ok('v2.5: only ham and GMRS transmit', r == [0, 0, 0, 1, 1, 1, 1], r)
    r = pg.evaluate(MK, [F, 7]); ok('v2.4: as that firmware does it', r == [0, 0, 0, 0, 0, 0, 1], r)
    r = pg.evaluate(MK, [F, None]); ok('without settings: like v2.5', r == [0, 0, 0, 1, 1, 1, 1], r)
    pg.evaluate(MK, [F, 8]); pg.click('nav >> text=Channels')
    def allow(n, v):
        pg.click(f'text="T{n}"'); s = pg.locator('select', has=pg.locator('option', has_text='Receive only')).first; was = s.input_value(); s.select_option(v); return was
    ok('shown as receive only', allow(3, '0') == '1'); ok('and transmits when chosen', pg.evaluate("[getCh(3).perm,img[32*3+19]]") == [0, 0xa0])
    ok('back to receive only', allow(3, '1') == '0' and pg.evaluate("[getCh(3).perm,img[32*3+19]]") == [1, 0xa1])
    ok('ham channel to receive only', allow(0, '1') == '0' and pg.evaluate("img[19]") == 0xa1)
    pg.click('nav >> text=Settings'); t = pg.inner_text('.page'); ok('the menu numbers', all(x in t for x in ('Squelch (menu 1)', 'Zone (menu 16)', 'Dual watch (menu 18)', 'Startup beep (menu 32)', 'Key beep (menu 31)', 'VOX (menu 41)')), t)
    pg.evaluate(MK, [F, 7]); pg.click('nav >> text=Settings'); t = pg.inner_text('.page'); ok('and those of v2.4', all(x in t for x in ('Zone (menu 15)', 'Dual watch (menu 17)', 'Startup beep (menu 31)', 'VOX (menu 40)')), t)
    print('errors', errs); b.close()
s.kill(); print('failed:', bad + len(errs))
