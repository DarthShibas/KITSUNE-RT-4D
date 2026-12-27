# The Update button, against a local copy of update/: good update, relaunch, and everything that can go wrong. update.py CPS_DIR
import hashlib, http.server, os, re, shutil, subprocess, sys, threading, time
from playwright.sync_api import sync_playwright
CPS = os.path.abspath(sys.argv[1]); T = '/tmp/kupd'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T + '/web')
APP, UPD, WEB = T + '/app', T + '/Updates', T + '/web'; bad = 0
def say(n, ok, x=''): global bad; bad += not ok; print('ok  ' if ok else 'BAD ', n, '' if ok else x)
shutil.copytree(CPS, APP)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a): super().__init__(*a, directory=WEB)
    def log_message(s, *a): pass
w = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=w.serve_forever, daemon=True).start()
sha = lambda b: hashlib.sha256(b).hexdigest(); CUR = re.search(r'Version ([\d.]+)<', open(APP + '/index.html').read())[1]
def publish(v, edit=lambda n, d: d, extra=b'', lie=None, names=lambda n: n):
    head, body = [], b''
    for f in ['index.html', 'server.pl'] + ['radios/' + x for x in os.listdir(CPS + '/radios')] + ['firmware/' + x for x in os.listdir(CPS + '/firmware')]:
        d = open(CPS + '/' + f, 'rb').read()
        if f == 'index.html': d = d.replace(f'Version {CUR}<'.encode(), f'Version {v}<'.encode())
        d = edit(f, d); head.append(f'{sha(d)} {len(d)} {names(f)}'); body += d
    b = '\n'.join(head).encode() + b'\n\n' + body + extra
    open(WEB + '/n.bundle', 'wb').write(b)
    open(WEB + '/latest.txt', 'w').write(f'KITSUNE-CPS-UPDATE 1\nversion {v}\nbundle n.bundle {len(b)} {lie or sha(b)}\nfw rt752 MIKA v9.9\nnote A test note\n')
def launch():
    s = subprocess.Popen(['perl', APP + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_UPDATES': UPD, 'KITSUNE_FROM': f'http://127.0.0.1:{w.server_port}', 'KITSUNE_STORE': T + '/bk', 'no_proxy': '127.0.0.1'}, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    return s, s.stdout.readline().strip()
have = lambda: sorted(x for x in os.listdir(UPD) if x != 'firmware.txt') if os.path.isdir(UPD) else []
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome')
    def page(u): p = b.new_page(viewport={'width': 1240, 'height': 760}); p.errs = []; p.on('pageerror', lambda e: p.errs.append(str(e))); p.goto(u); p.wait_for_timeout(1500); return p
    ver = lambda p: p.inner_text('#ver').replace('Version ', '')
    def press(p): p.click('#bupd'); p.wait_for_selector('dialog button.go'); t = p.inner_text('#dlg'); return t
    publish(CUR); s, u = launch(); p = page(u); say('newest already: quiet button', p.inner_text('#bupd') == 'Check for updates'); say('and says so', 'newest version' in press(p)); p.click('dialog button.go')
    def refused(n, want):
        t = press(p); p.click('dialog >> text=/^Update$/'); p.wait_for_selector('dialog >> text=/didn.t finish/', timeout=60000); t = p.inner_text('#dlg'); p.click('dialog button.go'); say(n, want in t and have() in ([], ['.new']) and ver(p) == CUR, (t, have()))
    publish('90.0', lie='0' * 64); refused('wrong checksum is thrown away', 'checksum')
    publish('90.0', extra=b'x'); refused('extra bytes are refused', 'length')
    publish('90.0', names=lambda n: '../../evil.js' if n == 'radios/rt4d.js' else n); refused('a path out of the folder is refused', 'a name'); say('nothing written outside', not os.path.exists(T + '/evil.js'))
    publish('90.0', edit=lambda n, d: b'this is not perl (' if n == 'server.pl' else d); refused('a broken helper is refused', 'helper')
    os.remove(WEB + '/n.bundle'); refused('interrupted download', 'finish')
    publish('90.0'); p.evaluate("()=>{img=R.blank();dirty=true;keep()}"); say('unsaved work stops it', 'Save first' in press(p)); p.click('dialog button.go'); p.evaluate("()=>{dirty=false;img=null;keep()}")
    p.reload(); p.wait_for_timeout(1500); say('button offers it', p.inner_text('#bupd') == 'Update to 90.0'); t = press(p); say('shows news and firmware', 'A test note' in t and 'RT-752: MIKA v9.9' in t, t); p.screenshot(path='/tmp/upd.png')
    p.click('dialog >> text=/^Update$/'); p.wait_for_selector('#ver:text-is("Version 90.0")', timeout=60000); p.wait_for_timeout(1500)
    t = p.inner_text('#dlg'); say('says that it worked, once', 'Updated to 90.0' in t and 'no need to close' in t and 'A test note' in t and 'New radio firmware' not in t, t); p.click('dialog button.go')
    p.reload(); p.wait_for_timeout(1500); say('not again after a reload', not p.is_visible('#dlg'))
    say('new version runs in the same tab', ver(p) == '90.0' and p.url == u and not p.errs, p.errs); say('marked as good', open(UPD + '/90.0/tries').read() == '0')
    say('firmware comes from the update', p.evaluate("async()=>(await(await api('/firmware?f='+RADIOS.find(r=>r.id==='rt752').fw.file)).arrayBuffer()).byteLength") == 122880)
    say('app itself unchanged', subprocess.run(['diff', '-r', CPS, APP]).returncode == 0)
    p.evaluate("api('/quit').catch(()=>{})"); s.wait(5); p.close()
    s, u = launch(); p = page(u); say('opened again: starts the new version, no message', ver(p) == '90.0' and not p.is_visible('#dlg'))
    publish('90.5', edit=lambda n, d: re.sub(rb"fw:\{name:'MIKA v[\d.]+'", b"fw:{name:'MIKA v9.9'", d) if n == 'radios/rt752.js' else d); p.reload(); p.wait_for_timeout(1500); press(p); p.click('dialog >> text=/^Update$/'); p.wait_for_selector('#ver:text-is("Version 90.5")', timeout=60000); p.wait_for_timeout(1500)
    t = p.inner_text('#dlg'); say('names the new firmware only', 'RT-752: MIKA v9.9' in t and 'RT-890' not in t, t); p.click('dialog button.go')
    publish('90.10', edit=lambda n, d: d.replace(b"'use strict';", b"'use strict';)(", 1) if n == 'index.html' else d); p.reload(); p.wait_for_timeout(1500); press(p); p.click('dialog >> text=/^Update$/'); p.wait_for_selector('#ver:text-is("Version 90.10")', timeout=60000); s.kill(); s.wait(); p.close()
    seen = []
    for _ in range(3): s, u = launch(); p = page(u); seen.append(ver(p)); s.kill(); s.wait(); p.close()
    say('a version whose page is broken is dropped for the one before', seen[-1] == '90.5' and seen[0] == '90.10', seen)
    open(APP + '/index.html', 'r+').write(open(APP + '/index.html').read().replace(f'Version {CUR}<', 'Version 95.0<')); s, u = launch(); p = page(u); say('a newer app from a .dmg wins, old updates are removed', ver(p) == '95.0' and have() == [], (ver(p), have()))
    w.shutdown(); w.server_close(); say('no internet: says so', 'reach GitHub' in press(p)); s.kill(); b.close()
print('failed:', bad); sys.exit(bad > 0)
