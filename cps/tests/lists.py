# The pages FCC rules and Band plan: the lists from GitHub and without internet, dates before and after a start, every license against the FCC's
# table typed in here once more, the question "May I transmit on", and lists that are wrong.   lists.py
import datetime, functools, http.server, os, re, shutil, subprocess, sys, threading
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = '/tmp/lists'; shutil.rmtree(T, ignore_errors=True); bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x)[:900], flush=True)
rd = lambda p: open(p, encoding='utf-8').read()
os.makedirs(T + '/up'); W = T + '/up/'
for n in ('rules', 'bands', 'channels'): shutil.copy(f'{ROOT}/update/{n}.txt', W); ok(f'{n}.txt: the program has the same as GitHub', rd(f'{ROOT}/update/{n}.txt') == rd(f'{ROOT}/cps/{n}.txt'))
sys.path.insert(0, ROOT + '/cps'); sys.dont_write_bytecode = True; import lists
for n in ('rules', 'bands', 'channels'): ok(f'   {n}.txt is written right', not lists.check(n, rd(W + n + '.txt')))
for n, a, b in (('rules', '2027-01-27 TGEM', '2025-01-27 TGEM'), ('rules', 'www.arrl.org', 'www.example.com'), ('bands', 'seg GE 1.8 2 all', 'seg GE 1.8 3 all'), ('bands', 'spot data 14.074', 'spot data 15.074'), ('channels', 'the first place to call|1', 'the first place to call|2'), ('channels', 'the first place to call|1', 'the first place to call'), ('channels', '- NOAA 2|', '- NOAA 1|')): ok(f'   the script refuses {b}', lists.check(n, rd(W + n + '.txt').replace(a, b)))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
w = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=W)); threading.Thread(target=w.serve_forever, daemon=True).start()
def launch(port):
    s = subprocess.Popen(['perl', ROOT + '/cps/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_UPDATES': T + '/Updates', 'KITSUNE_FROM': f'http://127.0.0.1:{port}', 'KITSUNE_STORE': T + '/bk', 'no_proxy': '127.0.0.1'}, stdout=subprocess.PIPE, text=True)
    return s, re.search(r'http://\S+', s.stdout.readline())[0]
# 47 CFR 97.301 and 97.305 for Region 2, MHz: M Morse only, D Morse and data, V voice, A everything
FCC = {'T': '3.525 3.6 M,7.025 7.125 M,21.025 21.2 M,28 28.3 D,28.3 28.5 V',
       'G': '1.8 2 A,3.525 3.6 D,3.8 4 V,7.025 7.125 D,7.175 7.3 V,10.1 10.15 D,14.025 14.15 D,14.225 14.35 V,18.068 18.11 D,18.11 18.168 V,21.025 21.2 D,21.275 21.45 V,24.89 24.93 D,24.93 24.99 V,28 28.3 D,28.3 29.7 V',
       'E': '1.8 2 A,3.5 3.6 D,3.6 4 V,7 7.125 D,7.125 7.3 V,10.1 10.15 D,14 14.15 D,14.15 14.35 V,18.068 18.11 D,18.11 18.168 V,21 21.2 D,21.2 21.45 V,24.89 24.93 D,24.93 24.99 V,28 28.3 D,28.3 29.7 V'}
UP = '50 50.1 M,50.1 54 A,144 144.1 M,144.1 148 A,222 225 A,420 450 A,902 928 A,1240 1300 A'; M60 = '5.3306 5.3334 A,5.3466 5.3494 A,5.3515 5.3665 A,5.3716 5.3744 A,5.4036 5.4064 A'
K = {'M': 'cw', 'D': 'data', 'V': 'voice', 'A': 'all'}
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []
    def page(u, tab, on='2026-12-28', width=1240):
        g = b.new_page(viewport={'width': width, 'height': 900}, timezone_id='America/New_York'); g.on('pageerror', lambda e: errs.append(str(e))); g.clock.set_fixed_time(on + 'T23:30:00-05:00'); g.goto(u); g.click(f'nav >> text={tab}'); g.wait_for_timeout(900); return g
    s, u = launch(w.server_port); p = page(u, 'FCC rules'); t = p.inner_text('.page'); p.screenshot(path='/tmp/rules.png'); cards = lambda: p.locator('.card h3').all_inner_texts()
    ok('FCC rules: works with no file open', 'The license fee goes from $35 to $45' in t); ok('   coming up first, with the days left', 'Starts January 27, 2027 (in 30 days)' in t and cards()[0].startswith('The license fee') and 'Starts July 1, 2027' in t, t)
    n = p.locator('.card').count(); ok('   every entry is there', n == rd(W + 'rules.txt').count('\nitem '), n); ok('   says when it was checked', 'Last compared with the sources on December 28, 2026.' in t and 'be reached' not in t and 'a while ago' not in t)
    ok('   proposals are named as that', t.count('Not a rule') == rd(W + 'rules.txt').count('\nitem idea'))
    for c, name in (('T', 'Technician'), ('G', 'General'), ('E', 'Extra'), ('M', 'GMRS')):
        p.click(f'.who >> text="{name}"'); want = len([x for x in re.findall(r'^item .* (\w+)$', rd(W + 'rules.txt'), re.M) if c in x]); ok(f'   {name}: only what is about it', p.locator('.card').count() == want and all(name in x for x in p.locator('.card p:nth-of-type(1)').all_inner_texts()), want)
    p.click('.who >> text="All"'); hrefs = p.eval_on_selector_all('.page a', 'a=>a.map(x=>[x.protocol,x.hostname,x.target,x.rel])'); ok('   links go only to the FCC, the government, the ARRL and the NCVEC', all(h[0] == 'https:' and re.search(r'(^|\.)(gov|arrl\.org|ncvec\.org)$', h[1]) and 'noopener' in h[3] for h in hrefs), hrefs); p.close()
    for on, want in (('2027-01-26', 'Starts January 27, 2027 (tomorrow)'), ('2027-01-27', 'Starts today'), ('2027-01-28', 'In effect since January 27, 2027')): p = page(u, 'FCC rules', on); ok(f'   on {on}: {want}', want in p.locator('.card', has_text='$45').inner_text(), p.inner_text('.page')[:500]); p.close()
    p = page(u, 'FCC rules', '2027-06-30'); ok('   an old list says so', 'a while ago' in p.inner_text('.page')); p.close()
    p = page(u, 'Band plan'); t = p.inner_text('.page')
    for c, name in (('T', 'Technician'), ('G', 'General'), ('E', 'Extra')):
        p.click(f'.who >> text="{name}"'); got = sorted(p.evaluate("c=>plan(LISTS.bands.t).bands.flatMap(b=>mine(b,c).map(s=>[s.lo,s.hi,s.kind]))", c)); want = sorted([float(x.split()[0]), float(x.split()[1]), K[x.split()[2]]] for x in (FCC[c] + ',' + UP + ('' if c == 'T' else ',' + M60)).split(','))
        ok(f'Band plan, {name}: the same as the FCC’s table', got == want, [x for x in got if x not in want] + [x for x in want if x not in got]); ok('   and the page shows them all', p.locator('.band i').count() == len(want) and p.locator('.card .key b').count() == len(want))
        if c == 'T': t = p.inner_text('.page'); ok('   bands that aren’t yours are named', 'Not with a Technician license: 160 meters, 60 meters, 30 meters, 20 meters, 17 meters, 12 meters.' in t, t[-900:]); ok('   no FT8 on 40 meters for a Technician', not p.evaluate("(()=>{const b=plan(LISTS.bands.t).bands.find(b=>b.lo===7);return b.spot.some(s=>s.text==='FT8'&&fits(b,'T',s))})()")); p.screenshot(path='/tmp/bands_t.png', full_page=False)
        if c == 'G': p.locator('.card:has(h3:text("20 meters"))').locator('summary').click(); p.locator('.card:has(h3:text("20 meters"))').scroll_into_view_if_needed(); p.screenshot(path='/tmp/bands_g.png')
    def ask(f): p.fill('#ask', f); return p.inner_text('.page [role=status]')
    for f, yes, no in (('146.52', ['2 meters', 'Technician: voice, data and Morse'], ['edge']), ('7.074', ['Technician: Morse only', 'General: Morse and data'], ['no, not']), ('7074', ['7.074 MHz'], []), ('14,2', ['Technician: no, not here', 'General: no, not here', 'Extra: voice'], ['edge']), ('14.349', ['edge'], []), ('7.1255', ['General: no', 'Extra: voice'], []), ('5.3305', ['General: voice', 'Technician: no'], ['edge']), ('436', ['only listen'], []), ('425', ['Line A'], []), ('462.55', ['GMRS channel 15', '50 watts', 'FRS channel 15', '2 watts'], []), ('467.5625', ['GMRS channel 8', 'FRS channel 8'], []), ('467.725', ['GMRS repeater channel 22', 'Only what you send to a repeater'], ['Without']), ('151.82', ['MURS channel 1'], []), ('155', ['isn’t on this page', 'don’t transmit'], []), ('14.18', ['General: no'], []), ('', [], ['MHz']), ('abc', [], ['MHz'])):
        a = ask(f); ok(f'   “{f}”: {" / ".join(yes) or "nothing"}', all(x in a for x in yes) and not any(x in a for x in no), a)
    ask('')
    for name, k in (('GMRS', 'M'), ('No license', 'N')): p.click(f'.who >> text="{name}"'); f = p.evaluate("k=>plan(LISTS.bands.t).chan.filter(c=>c.w===k).flatMap(c=>c.f)", k); a = [round(462.55 + .025 * i, 4) for i in range(8)]; c = [round(462.5625 + .025 * i, 4) for i in range(7)]; want = a + c + [x + 5 for x in c] + ([x + 5 for x in a] if k == 'M' else [151.82, 151.88, 151.94, 154.57, 154.6]); ok(f'Band plan, {name}: every channel', sorted(map(lambda x: round(x, 4), f)) == sorted(round(x, 4) for x in want), f); p.screenshot(path=f'/tmp/bands_{k}.png')
    p.close(); p = page(u, 'Band plan', width=600); ok('fits a narrow window', p.evaluate("document.documentElement.scrollWidth<=600&&document.querySelector('.page').scrollWidth<=document.querySelector('.page').clientWidth"))
    p.close(); good = rd(W + 'rules.txt'); show = lambda: (page(u, 'FCC rules'))
    for what, x in (('a link to somewhere else', good.replace('www.arrl.org', 'www.example.com', 1)), ('a line of another kind', good + 'script x\n'), ('an older list', good.replace('checked 2026-12-28', 'checked 2026-01-01').replace('$45', '$99')), ('not a list', '<html>')):
        open(W + 'rules.txt', 'w').write(x); p = show(); t = p.inner_text('.page'); ok(f'{what}: the program uses its own', 'to $45' in t and 'example.com' not in p.content() and p.evaluate("LISTS.rules.from") == 'program', t[:300]); p.close()
    open(W + 'rules.txt', 'w').write(good.replace('checked 2026-12-28', 'checked 2027-02-01').replace('The license fee goes', '<b>The fee</b> goes')); p = show(); t = p.inner_text('.page'); ok('a newer list shows without a new version', '<b>The fee</b> goes' in t and 'February 1, 2027' in t, t[:300]); p.close(); s.kill(); s.wait()
    s, u = launch(w.server_port); chans = lambda: (lambda g: (g.evaluate('empty()'), g.click('nav >> text=Add channels'), g.wait_for_timeout(900), g)[-1])(page(u, 'Help')); p = chans(); ok('channels with their ranks come from GitHub', p.evaluate('LISTS.channels.from') == 'github'); p.close(); open(W + 'channels.txt', 'a').write('ch 146.5200 146.5200 FM - X|what|1|2\n'); p = chans(); ok('   with a line that is wrong the program uses its own', p.evaluate('LISTS.channels.from') == 'program'); p.close(); s.kill(); s.wait()
    s, u = launch(1); p = page(u, 'FCC rules'); t = p.inner_text('.page'); ok('without internet: the list is there and says so', 'to $45' in t and 'couldn’t be reached' in t, t[:400]); p.click('nav >> text=Band plan'); p.wait_for_timeout(500); ok('   the band plan too', '146.520' in p.content() and 'couldn’t be reached' in p.inner_text('.page')); p.close(); s.kill(); s.wait(); ok('no errors on the page', not errs, errs)
print('all ok' if not bad else f'{bad} BAD'); sys.exit(bad > 0)
