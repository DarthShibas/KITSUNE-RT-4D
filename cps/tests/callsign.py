# The button Call Sign Lookup, with a stand-in that answers as https://hamdb.org/api describes it. Made-up people, and nothing goes to the internet.   callsign.py
import http.server, json, os, re, shutil, subprocess, sys, threading, time
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = '/tmp/callsign'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); bad = 0; asked = []; how = {'x': 'good'}
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x)[:900], flush=True)
K = 'call class expires status grid lat lon fname mi name suffix addr1 addr2 state zip country'.split(); who = lambda **k: {x: k.get(x, '') for x in K}
DB = {'N0CALL': who(call='N0CALL', **{'class': 'E'}, expires='01/19/2031', status='A', grid='AA00aa', lat='41.5', lon='-72.25', fname='Pat', mi='Q', name='Example', suffix='Jr', addr1='1 Made Up St', addr2='Nowhere', state='CT', zip='00000', country='United States'),
      'N0OLD': who(call='N0OLD', **{'class': 'T'}, expires='02/03/2020', status='E', fname='Old', name='<b>Timer</b>', country='United States'), 'N0CLB': who(call='N0CLB', expires='03/04/2033', status='A', name='Made Up Radio Club', country='United States'),
      'VE0XX': who(call='VE0XX', **{'class': 'Basic'}, expires='31/12/2030', status='', fname='Sam', name='Maple', country='Canada')}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def go(s, code, b, head={}): s.send_response(code); [s.send_header(*x) for x in head.items()]; s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        asked.append((s.path, s.headers.get('User-Agent'))); p = s.path.split('/'); m = how['x']
        if m == 'moved' and p[1] != 'v1': return s.go(301, b'', {'Location': '/v1' + s.path})
        if m == 'down': return s.go(503, b'busy')
        if m == 'odd': return s.go(200, b'{"nothing": 1}')
        if m == 'html': return s.go(200, b'<html>')
        if p[-3] == 'N0OLD': time.sleep(.8)
        c = DB.get(p[-3]); s.go(200, json.dumps({'hamdb': {'version': '1', 'callsign': c or {k: 'NOT_FOUND' for k in K}, 'messages': {'status': 'OK' if c else 'NOT_FOUND'}}}).encode())
w = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=w.serve_forever, daemon=True).start()
def launch(ham): s = subprocess.Popen(['perl', ROOT + '/cps/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_UPDATES': T + '/Updates', 'KITSUNE_FROM': 'http://127.0.0.1:1', 'KITSUNE_STORE': T + '/bk', 'KITSUNE_HAM': ham, 'no_proxy': '127.0.0.1'}, stdout=subprocess.PIPE, text=True); return s, re.search(r'http://\S+', s.stdout.readline())[0]
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []; s, u = launch(f'http://127.0.0.1:{w.server_port}')
    def page(u, width=1240): p = b.new_page(viewport={'width': width, 'height': 900}, timezone_id='America/New_York'); p.on('pageerror', lambda e: errs.append(str(e))); p.clock.set_fixed_time('2026-12-28T12:00:00-05:00'); p.goto(u); return p
    p = page(u); box = p.locator('#dlg [role=status]')
    def look(c, wait=True): p.fill('#dlg input', c); p.press('#dlg input', 'Enter'); wait and p.wait_for_function("()=>!/^Looking/.test(document.querySelector('#dlg [role=status]').textContent)"); return box.inner_text()
    p.click('header >> text=Call Sign Lookup'); ok('the button is at the top, and works without a file', p.is_visible('#dlg input') and p.evaluate("document.activeElement===document.querySelector('#dlg input')"))
    t = look('n0call'); ok('a call sign: name, license, status, address, grid', all(x in t for x in ('N0CALL', 'Pat Q Example Jr', 'Amateur Extra', 'Active until January 19, 2031', '1 Made Up St', 'Nowhere, CT 00000', 'AA00aa', '41.5000, -72.2500')), t); p.screenshot(path='/tmp/call.png')
    ok('   asked as they describe it, with the name of the program', asked[-1][0] == '/N0CALL/json/KITSUNE-CPS' and asked[-1][1].startswith('KITSUNE-CPS/'), asked[-1]); a = p.eval_on_selector_all('#dlg a', 'a=>a.map(x=>[x.href,x.rel])'); ok('   a link to its page there', a == [['https://hamdb.org/N0CALL', 'noopener noreferrer']], a)
    t = look('N0OLD'); ok('expired: says so', 'Expired, February 3, 2020' in t and 'Technician' in t, t); ok('   text stays text', '<b>Timer</b>' in t); t = look('n0clb'); ok('a club', 'Made Up Radio Club' in t and 'No class: a club' in t, t); t = look('ve0xx'); ok('another country: the date as it comes', '31/12/2030' in t and 'Basic' in t and 'Canada' in t and 'club' not in t, t)
    n = len(asked); look(' N0CALL/P '); ok('with /P, spaces, small letters', asked[-1][0].startswith('/N0CALL/') and p.input_value('#dlg input') == 'N0CALL'); look('KH6/N0CALL'); ok('   and with a country in front', asked[-1][0].startswith('/N0CALL/'), asked[-1])
    t = look('N0NE'); ok('not there: says so', 'has no ham call sign N0NE' in t and 'New licenses' in t, t); t = look('WRZZ000'); ok('a GMRS call sign: says where those are', 'looks like a GMRS call sign' in t and p.locator('#dlg a').get_attribute('href').startswith('https://wireless2.fcc.gov/'), t)
    n = len(asked); t = look(''); ok('nothing entered', 'Enter a call sign' in t and len(asked) == n); t = look('HELLO'); ok('not a call sign: isn’t sent', 'letters and digits' in t and len(asked) == n, t)
    look('N0OLD', False); t = look('N0CALL'); p.wait_for_timeout(1200); ok('two in a row: the last one counts', 'Pat Q Example' in box.inner_text())
    how['x'] = 'moved'; ok('if the site moves it still works', 'Pat Q Example' in look('N0CALL'))
    for m, want in (('down', "didn't give an answer (503)"), ('odd', 'answer wasn’t what'), ('html', "didn't give an answer")): how['x'] = m; t = look('N0CALL'); ok(f'   {m}: {want}', want in t, t)
    how['x'] = 'good'; p.click('dialog >> text=/^Close$/'); p.click('header >> text=Call Sign Lookup'); ok('opened again: the last call sign is in the box', p.input_value('#dlg input') == 'N0CALL'); p.keyboard.press('Escape'); ok('   Escape closes it', not p.evaluate("document.querySelector('#dlg').open")); p.select_option('#radio', 'rt752'); p.evaluate('empty();draw()'); ok('   the program goes on as before', p.is_visible('#main table')); p.close(); s.kill(); s.wait()
    ok('nothing is kept', not any('N0CALL' in open(os.path.join(d, f), errors='ignore').read() for d, _, fs in os.walk(T) for f in fs))
    s, u = launch('http://127.0.0.1:1'); p = page(u, 640); box = p.locator('#dlg [role=status]'); p.click('header >> text=Call Sign Lookup'); ok('without internet: says so', "Couldn't reach HamDB.org" in look('N0CALL')); ok('fits a narrow window', p.evaluate('document.documentElement.scrollWidth<=640')); s.kill(); ok('no errors on the page', not errs, errs)
print('all ok' if not bad else f'{bad} BAD'); os._exit(bad > 0)
