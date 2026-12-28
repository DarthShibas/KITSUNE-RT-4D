# The page Add channels: every ready-made list into every radio, places, the files of RepeaterBook and RadioReference, and both sites with stand-ins
# that answer as their descriptions say. No real login, and nothing goes to the internet.   adding.py
import functools, http.server, json, os, re, shutil, stat, subprocess, sys, threading, time, urllib.parse as U, xml.etree.ElementTree as X
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); T = '/tmp/adding'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T); bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else repr(x)[:900], flush=True)
TOKEN, AGENT, USER, PASS, APP = 'rbuapp_made-up.1', 'KITSUNE-CPS/1.0 (+https://example.org; me@example.org)', 'made & up', 'p"a\\s<s\'é', 'key-1234'; rbq, rrq, args, mode = [], [], set(), {'rb': 'good', 'rr': 'good'}
def rep(call, f, i, lat, lon, **k): return {'State ID': '36', 'Rptr ID': 1, 'Frequency': f, 'Input Freq': i, 'PL': '', 'TSQ': '', 'Nearest City': 'Town ' + call, 'Landmark': 'Hill', 'State': 'Somewhere', 'Lat': lat, 'Long': lon, 'Callsign': call, 'Use': 'OPEN', 'Operational Status': 'On-air', 'FM Analog': 'Yes', 'FM Bandwidth': '', 'DMR': 'No', 'DMR Color Code': '', 'D-Star': 'No', 'NXDN': 'No', 'APCO P-25': 'No', 'M17': 'No', 'Tetra': 'No', 'System Fusion': 'No', **k}
RB = [rep('AAA', '146.94000', '146.34000', '40.75', '-73.99', PL='100.0', TSQ='100.0'), rep('BBB', '444.00000', '449.00000', '41.00', '-73.99', DMR='Yes', **{'FM Analog': 'No', 'DMR Color Code': '7'}), rep('CCC', '147.00000', '147.60000', '40.80', '-74.00', DMR='Yes', PL='D023', **{'DMR Color Code': '1', 'System Fusion': 'Yes'}),
      rep('DDD', '145.23000', '144.63000', '40.70', '-74.00', Use='PRIVATE'), rep('EEE', '224.80000', '223.20000', '40.70', '-74.00', **{'Operational Status': 'Off-air'}), rep('FFF', '442.10000', '447.10000', '40.70', '-74.00', **{'FM Analog': 'No', 'D-Star': 'Yes'}), rep('GGG', '53.11000', '52.11000', '42.00', '-73.99', PL='127.3')]
env = lambda b: f'<?xml version="1.0" encoding="ISO-8859-1"?><SOAP-ENV:Envelope xmlns:SOAP-ENV="http://schemas.xmlsoap.org/soap/envelope/"><SOAP-ENV:Body>{b}</SOAP-ENV:Body></SOAP-ENV:Envelope>'
sub = lambda i, n: f'<item><scid>{i}</scid><scName>{n}</scName></item>'; frq = lambda **k: '<item>' + ''.join(f'<{a}>{b}</{a}>' for a, b in k.items() if a != 'tag') + f"<tags><item><tagId>1</tagId><tagDescr>{k.get('tag', 'Other')}</tagDescr></item></tags></item>"
RR = {('getZipcodeInfo', '10001'): '<zipCode>10001</zipCode><city>Caf\xe9ville</city><stid>36</stid><ctid>77</ctid>',
      ('getCountyInfo', '77'): f"<ctid>77</ctid><countyName>Caf\xe9</countyName><cats><item><cid>1</cid><cName>Public Safety</cName><subcats>{sub(11, 'Fire &amp; rescue')}{sub(12, 'Police')}</subcats></item></cats><agencyList><item><aid>5</aid><aName>Big Airport</aName><aType>1</aType></item></agencyList>",
      ('getStateInfo', '36'): '<stid>36</stid><stateName>Somewhere</stateName><agencyList><item><aid>6</aid><aName>State Railroads</aName><aType>1</aType></item></agencyList>',
      ('getAgencyInfo', '5'): f"<aid>5</aid><cats><item><cid>2</cid><cName>Aviation</cName><subcats>{sub(21, 'Tower')}</subcats></item></cats>",
      ('getMode', '0'): ''.join(f'<item><mode>{i}</mode><modeName>{n}</modeName></item>' for i, n in enumerate(['FM', 'FMN', 'AM', 'DMR', 'P25'], 1)),
      ('getSubcatFreqs', '11'): frq(out='154.25000', **{'in': '0.00000'}, alpha='FIRE 1', descr='Caf\xe9 dispatch', tone='127.3 PL', mode=2, tag='Fire Dispatch') + frq(out='453.10000', **{'in': '458.10000'}, alpha='FIRE 2', descr='Repeater', tone='023 DPL', mode=2, tag='Fire-Tac') + frq(out='460.50000', **{'in': '465.50000'}, alpha='FIRE D', descr='Digital', tone='', colorCode=3, slot=2, mode=4, tag='Fire-Tac') + frq(out='154.80000', **{'in': '0.0'}, alpha='P25 ONE', descr='x', tone='293 NAC', mode=5, tag='Law Dispatch'),
      ('getSubcatFreqs', '21'): frq(out='118.70000', **{'in': '0.00000'}, alpha='TOWER', descr='Tower', tone='CSQ', mode=3, tag='Aircraft')}
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def go(s, code, body, head={}):
        s.send_response(code); [s.send_header(*x) for x in head.items()]; s.send_header('Content-Length', str(len(body))); s.end_headers(); s.wfile.write(body)
    def do_GET(s):
        p = U.urlparse(s.path); q = dict(U.parse_qsl(p.query)); rbq.append((p.path, q, dict(s.headers))); time.sleep(.15); m = mode['rb']
        if m == 'good': return s.go(200, json.dumps({'count': len(RB), 'results': RB}).encode())
        if m == 'away': return s.go(302, b'', {'Location': '/elsewhere'})
        code, e = m; s.go(code, json.dumps({'ok': False, 'error_code': e}).encode())
    def do_POST(s):
        b = s.rfile.read(int(s.headers['Content-Length'])); x = X.fromstring(b); c = x[0][0]; op = c.tag.split('}')[1]; a = {e.tag: e.text for e in c.find('authInfo')}; n = next((e.text for e in c if e.tag != 'authInfo'), ''); rrq.append((op, n, a, c, dict(s.headers))); time.sleep(.05)
        if mode['rr'] != 'good': return s.go(500, env('<SOAP-ENV:Fault><faultcode>AUTH</faultcode><faultstring>Invalid Username or Password.</faultstring></SOAP-ENV:Fault>').encode('latin-1'))
        s.go(200, env(f"<{op}Response><return>{RR.get((op, n), '')}</return></{op}Response>").encode('latin-1'))
w = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=w.serve_forever, daemon=True).start(); B = f'http://127.0.0.1:{w.server_port}'
def peek():   # what other programs on the computer could see
    while True:
        for d in filter(str.isdigit, os.listdir('/proc')):
            try: args.add(open(f'/proc/{d}/cmdline', 'rb').read()) if 'curl' in open(f'/proc/{d}/comm').read() else None
            except OSError: pass
        time.sleep(.01)
threading.Thread(target=peek, daemon=True).start()
def launch(**k):
    s = subprocess.Popen(['perl', ROOT + '/cps/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_UPDATES': T + '/Updates', 'KITSUNE_FROM': 'http://127.0.0.1:1', 'KITSUNE_STORE': T + '/bk', 'KITSUNE_RB': B + '/api/export.php', 'KITSUNE_RR': B + '/soap2/index.php', 'no_proxy': '127.0.0.1', **k}, stdout=subprocess.PIPE, text=True)
    return s, re.search(r'http://\S+', s.stdout.readline())[0]
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); errs = []; s, u = launch()
    def page(r, u=u): g = b.new_page(viewport={'width': 1240, 'height': 950}); g.on('pageerror', lambda e: errs.append(str(e))); g.goto(u); g.wait_for_timeout(300); g.select_option('#radio', r); g.evaluate('empty()'); g.click('nav >> text=Add channels'); g.wait_for_timeout(900); return g
    p = page('rt4d'); dlg = lambda: (p.wait_for_selector('#db button.go'), p.inner_text('#dlg'))[1]; shut = lambda: p.click('#db button >> nth=-1'); rows = lambda: [r.split('\t') for r in p.locator('tbody tr').all_inner_texts()]
    ch = lambda: p.evaluate("all(R.nch,hasCh).map(i=>{const c=getCh(i);return[c.name,c.rx/1e5,(c.tx||0)/1e5,c.mode,c.narrow,c.txt,c.rxt,rxOnly(c),c.cc,c.ts]})"); T3 = p.locator('.two .card h3').all_inner_texts()
    ok('the ready-made lists are there', len(T3) == 13 and all(any(x in t for t in T3) for x in ('GMRS', 'MURS', 'MARS', 'Air', 'Railroad', 'Marine', 'ISS', 'Satellites', 'SHTF 200')), T3); p.screenshot(path='/tmp/add1.png', full_page=False)
    ids = p.evaluate('RADIOS.map(r=>r.id)'); sums = {}
    for r in ids:
        p.select_option('#radio', r); p.evaluate('empty()'); n0 = {}; allbad = []
        for i in range(13):
            p.evaluate("tab='Add channels';FIND.rows=null;draw()"); p.wait_for_timeout(60); name = p.locator('.two .card h3').nth(i).evaluate('e=>e.firstChild.textContent'); p.locator('.two .card >> text=Look and add…').nth(i).click(); before = len(ch()); m = re.search(r'Add (\d+)', p.inner_text('.bar button.go')); want = int(m[1]); room = p.evaluate('R.nch-all(R.nch,hasCh).length')
            if want: p.click('.bar button.go'); dlg(); p.click('#db button.go'); p.wait_for_timeout(60)
            c = ch()[before:]; n0[name] = len(c)
            if len(c) != min(want, room): allbad.append((name, want, len(c)))
            for x in c:
                if not x[7] and not (p.evaluate('f=>ham(Math.round(f*1e5))', x[2])) and not p.evaluate('!!R.fixed'): allbad.append(('transmits', x))
        ok(f'{r}: every list goes in, and only ham and GMRS can transmit', not allbad and sum(n0.values()) > 20, (allbad, n0)); sums[r] = n0
    print('     ', {r: sum(v.values()) for r, v in sums.items()}); ok('SSB satellites only on radios with SSB', bool(sums['rt890']['Satellites with SSB']) and not sums['rt752']['Satellites with SSB'], sums['rt890'])
    # on paper
    p.select_option('#radio', 'qrz1'); p.evaluate("empty();tab='Add channels';FIND.rows=null;draw()"); src = open(ROOT + '/update/channels.txt', encoding='utf-8').read().split('\nset ')
    for k, (name, part) in enumerate((x.split('\n')[0].split(' ', 1)[1], x) for x in src[1:]):
        if k == 7: p.close(); p = page('qrz1')   # Chrome stops a page after ten downloads in a row
        with p.expect_download() as d: p.locator('.two .card').filter(has=p.locator('h3', has_text=name)).locator('text=Save as PDF…').click()
        f = T + '/' + d.value.suggested_filename; d.value.save_as(f); t = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True, text=True); L = [re.split(r'[ |]', l, maxsplit=5) for l in part.split('\n') if l.startswith('ch ')]; names = [l[5].split('|')[0] for l in (x.split(' ', 5) for x in part.split('\n') if x.startswith('ch '))]
        miss = [(n, l[1]) for n, l in zip(names, L) if not re.search(rf'^ *\d+ *{re.escape(n)} +{re.escape(l[1])} ', t.stdout, re.M)]; ok(f'PDF of {name}: every channel, whatever the radio can do', not t.stderr and not miss and re.search(rf'^ *{len(names)} *{re.escape(names[-1])} ', t.stdout, re.M), (t.stderr, miss[:5]))
    c = p.locator('.two .card:has-text("SHTF")').inner_text(); D = re.search(r'^dates (\S+) (\S+)', src[1], re.M); say = lambda x: p.evaluate('x=>long(x)', x); f = subprocess.run(['pdftotext', '-layout', T + '/SHTF 200.pdf', '-'], capture_output=True, text=True).stdout.split('\f'); ok('SHTF 200: the date of the last change on the page, and at the bottom of every page of the PDF', 'Last updated' in c and say(D[1]) in c and len(f) == 6 and all('Last updated' in x and say(D[1]) in x for x in f[:5]), (c, len(f)))
    p.locator('.two .card:has-text("SHTF") >> text=Look and add…').click(); p.locator('.bar select').nth(2).select_option('Weather and warnings'); ok('a group of the list as a filter', len(rows()) == 7, rows())
    with p.expect_download() as d: p.click('.bar >> text=Save as PDF…')
    d.value.save_as(T + '/w.pdf'); t = subprocess.run(['pdftotext', '-layout', T + '/w.pdf', '-'], capture_output=True, text=True).stdout; ok('   and only that on paper', 'NOAA WX7' in t and 'GMRS' not in t.split('No.')[1], t); p.click('.bar >> text="Back"')
    p.select_option('#radio', 'rt4d'); p.evaluate("empty();tab='Add channels';FIND.rows=null;draw()"); p.locator('.two .card:has-text("Space station") >> text=Look and add…').click(); p.click('.bar button.go'); dlg(); p.click('#db button.go'); p.wait_for_timeout(100); c = ch()
    ok('ISS repeater: five steps down, one up, with its tone', [x for x in c if x[0] == 'ISS 1'][0][1:3] == [437.81, 145.99] and [x for x in c if x[0] == 'ISS 5'][0][1:3] == [437.79, 145.99] and all(x[5] == '67.0' and not x[7] for x in c if re.match(r'ISS \d', x[0])), c); ok('   pictures and packet only for listening', all(x[7] for x in c if x[0] in ('ISS PICT', 'ISS APRS', 'ISS PACK')), c)
    p.evaluate("tab='Add channels';draw()"); p.locator('.two .card:has-text("Space station") >> text=Look and add…').click(); ok('what the radio has already isn’t added again', 'Add 0' in p.inner_text('.bar button.go') and 'in the radio already' in p.inner_text('tbody'), rows()); p.click('.bar >> text="Back"')
    # SHTF 200 takes over what is the same but for its name, in every radio
    shtf = [b for b in src if b.split('\n')[0].endswith('when things go wrong')][0]
    for r in ids:
        p.select_option('#radio', r); p.evaluate("empty();tab='Add channels';FIND.rows=null;draw()")
        mine = p.evaluate('''()=>{const L=[['MY CALL',44600000,44600000,'',{high:false,scan:false}],['MY GMRS',46255000,46255000,'',{}],['TONED',46257500,46257500,'141.3',{}],['OLD MED',46300000,46300000,'',{narrow:true}],['MY MURS',15182000,15182000,'',{narrow:true,high:false}],['OTHER',44650000,44650000,'',{}]].filter(c=>typeof takes({...newCh(),rx:c[1],tx:c[2]})!=='string');L.forEach(([name,rx,tx,txt,o],i)=>setCh(i+2,{...newCh(),name,rx,tx,txt,...o,perm:0}));draw();return L.map(c=>c[0])}''')
        at = lambda n: mine.index(n) + 2; get = lambda i: p.evaluate('i=>{const c=getCh(i);return{...c,name:c.name.trim(),ro:rxOnly(c)}}', i); named = p.evaluate('R.nameLen'); fixed = p.evaluate('!!R.fixed'); old = get(at('OTHER')); murs = 'MY MURS' in mine and get(at('MY MURS'))['ro']; oldt = get(at('TONED')); full = p.evaluate('R.nch')
        p.locator('.two .card:has-text("SHTF") >> text=Look and add…').click(); n0 = int(re.search(r'Add (\d+)', p.inner_text('.bar button.go'))[1]); p.click('.bar button.go'); d = dlg(); p.click('#db button.go'); p.wait_for_timeout(120); c1, c2, c4 = get(at('MY CALL')), get(at('MY GMRS')), get(at('OLD MED')); allc = ch(); bad1 = []
        if named and not (c1['name'].startswith('70CM CA') and c2['name'] == 'GMRS 15' and c4['name'] == 'MED 1'): bad1.append(('names', c1['name'], c2['name'], c4['name']))
        if c1['scan'] or c1['high'] or c1['ro']: bad1.append(('its scan and power stay', c1))
        if not fixed and not c4['ro']: bad1.append(('listen only as in the list', c4))
        if 'MY MURS' in mine and (named and get(at('MY MURS'))['name'] != 'MURS 1' or get(at('MY MURS'))['ro'] != murs): bad1.append(('MURS may still transmit', get(at('MY MURS'))))
        if get(at('OTHER')) != old or get(at('TONED')) != oldt: bad1.append('another channel changed')
        k = [(x[1], x[2] or x[1], x[5], x[6]) for x in allc]
        if len(set(k)) != len(k): bad1.append(('twice', [x for x in k if k.count(x) > 1]))
        if len(allc) != min(full, n0 + 2): bad1.append(('number', len(allc), n0))
        if 'in the radio already' not in d or named and 'MY GMRS becomes GMRS 15' not in d: bad1.append(d)
        ok(f'{r}: SHTF 200 takes over channels that are the same, and only those', not bad1, bad1)
        if r not in ('tdm8s', 'uv5rx3'):
            before = p.evaluate('[...img].join()'); p.evaluate("tab='Add channels';FIND.rows=null;draw()"); p.locator('.two .card:has-text("SHTF") >> text=Look and add…').click(); p.click('.bar button.go'); d = dlg(); p.click('#db button.go'); p.wait_for_timeout(120); ok('   adding it again adds nothing', len(ch()) == len(allc) and ('go into free slots' not in d) and 'becomes' not in d and 'transmit outside' not in d and ('left out' in d) == (len(allc) == full) and (r == 'rt4d' or p.evaluate('[...img].join()') == before), (d, len(ch())))
    p.select_option('#radio', 'uv60d'); p.evaluate("empty();setCh(0,{...newCh(),name:'MINE',rx:44600000,tx:44600000});R.picker('').done([0],new Set())"); p.evaluate("(()=>{const q=R.picker('');q.el.value='1';q.done([0],new Set())})()"); z = p.evaluate('JSON.stringify(R.sets().map(s=>s.m))'); p.evaluate("tab='Add channels';FIND.rows=null;draw()"); p.locator('.two .card:has-text("SHTF") >> text=Look and add…').click(); p.click('.bar button.go'); dlg(); p.click('#db button.go'); p.wait_for_timeout(100); ok('UV60D: a channel stays in its zone', '0' in z and p.evaluate('JSON.stringify(R.sets().map(s=>s.m))') == z, z)
    p.evaluate("undo()"); ok('   Undo takes it all back', len(ch()) == 1 and ch()[0][0].strip() == 'MINE', ch()[:2]); p.select_option('#radio', 'rt4d'); p.evaluate("empty();tab='Add channels';FIND.rows=null;draw()"); p.locator('.two .card:has(h3:has-text("Weather")) >> text=Look and add…').click()
    p.evaluate("(()=>{setCh(0,{...newCh(),name:'MY WX',rx:16255000,tx:16255000,perm:1});draw()})()"); ok('other lists leave it alone', 'Add 6' in p.inner_text('.bar button.go') and 'in the radio already' in p.inner_text('tbody'), rows()); p.click('.bar >> text="Back"')
    # places
    for t, lat, lon in (('10001', 40.75, -74.0), ('10001-1234', 40.75, -74.0), ('99501', 61.22, -149.86), ('96910', 13.45, 144.75), ('40.75, -73.99', 40.75, -73.99), ('40.75N 73.99W', 40.75, -73.99), ('-33.9 151.2', -33.9, 151.2), ('FN30', 40.5, -73), ('fn30as', 40.77, -73.96)): g = p.evaluate('t=>spot(t)', t); ok(f'place “{t}”', g and abs(g['lat'] - lat) < .02 and abs(g['lon'] - lon) < .02, g)
    for t in ('00000', '1000', 'abc', '95, 10', '', '10, 200'): ok(f'   not a place: “{t}”', p.evaluate('t=>spot(t)', t) is None)
    ok('distance', abs(p.evaluate('miles({lat:40.75,lon:-73.99},{lat:41,lon:-73.99})') - 17.27) < .1); ok('nearest ZIP code', p.evaluate('nearZip({lat:40.75,lon:-74.0})').startswith('100') and p.evaluate('nearZip({lat:0,lon:-30})') is None)
    # RepeaterBook
    where = lambda t, m=50: (p.fill('.fm input >> nth=0', t), p.fill('.fm input >> nth=1', str(m)), p.press('.fm input >> nth=1', 'Tab')); field = lambda i, v: p.locator('.card .fm input').nth(i).fill(v)
    where('10001'); p.click('text=Search RepeaterBook'); ok('RepeaterBook: asks for the token first', 'token' in dlg() and not rbq); shut(); field(0, TOKEN); field(1, AGENT); p.click('text=Search RepeaterBook'); p.wait_for_selector('.scroll'); path, q, h = rbq[-1]
    ok('   the question is as they describe it', path == '/api/export.php' and q == {'qtype': 'prox', 'lat': '40.7500', 'lng': '-74.0000', 'dist': '50', 'dunit': 'm'} and h['X-RB-App-Token'] == TOKEN and h['User-Agent'] == AGENT, (path, q, h)); R0 = rows(); p.screenshot(path='/tmp/add2.png'); n = [r[1] for r in R0]
    ok('   private, off the air and too far are left out; near ones first', n.count('CCC') == 2 and set(n) == {'AAA', 'BBB', 'CCC', 'FFF'} and n[0] == 'AAA' and n[-1] == 'BBB', R0); ok('   D-STAR can’t be ticked, and says why', 'this radio can’t do' in [r for r in R0 if r[1] == 'FFF'][0][-1], R0)
    p.uncheck('text=Open to everybody'); p.uncheck('text=On the air'); p.fill('.bar input[type=number]', '200'); p.press('.bar input[type=number]', 'Tab'); ok('   the filters open up again', {'DDD', 'EEE', 'GGG'} <= {r[1] for r in rows()}, rows())
    p.locator('.bar select').nth(0).select_option('DMR'); ok('   by modulation', {r[1] for r in rows()} == {'BBB', 'CCC'}, rows()); p.locator('.bar select').nth(0).select_option(''); p.locator('.bar select').nth(1).select_option('6 m'); ok('   by band', [r[1] for r in rows()] == ['GGG'], rows()); p.locator('.bar select').nth(1).select_option(''); p.fill('.bar input[type=search]', 'town bbb'); ok('   by a word', [r[1] for r in rows()] == ['BBB']); p.fill('.bar input[type=search]', '')
    p.evaluate('empty();draw()'); p.locator('tbody tr:has-text("AAA") input').uncheck(); p.click('.bar button.go'); d = dlg(); ok('   DMR: says that a contact is missing', 'talkgroup' in d, d); p.click('#db button.go'); p.wait_for_timeout(150); c = {x[0] + x[3]: x for x in ch()}
    ok('   right channels in the radio', 'AAAFM' not in c and c['BBBDMR'][1:3] == [444, 449] and c['BBBDMR'][8] == 7 and c['CCCFM'][5] == 'D023N' and c['CCCFM'][6] == '' and c['GGGFM'][5] == '127.3' and not c['GGGFM'][7], c); ok('   and the Channels page shows them', p.inner_text('nav button[aria-selected=true]') == 'Channels')
    f = [T + '/Updates/logins.txt']; ok('token is kept for this user only', stat.S_IMODE(os.stat(f[0]).st_mode) == 0o600 and TOKEN in open(f[0]).read())
    p.click('nav >> text=Add channels'); p.locator('.card .fm select').first.select_option('1'); p.click('text=Search RepeaterBook'); p.wait_for_selector('.scroll'); ok('   GMRS repeaters are asked for as they want it', rbq[-1][1].get('stype') == 'gmrs', rbq[-1]); p.click('.bar >> text="Back"')
    for m, want in (((401, 'auth_invalid'), 'doesn\'t accept this token'), ((403, 'ua_mismatch'), 'exactly the one they approved'), ((422, 'response_outside_agreement'), 'shorter distance'), ((429, 'rate_limited'), 'asks to wait'), ('away', "didn't give a list")): k = len(rbq); mode['rb'] = m; p.click('text=Search RepeaterBook'); d = dlg(); ok(f'   {m}: {want}', want in d and len(rbq) == k + 1, (d, len(rbq) - k)); shut()
    # RadioReference
    cardR = p.locator('.card:has(h3:text("RadioReference, with your login"))'); cardR.locator('input').nth(0).fill(USER); cardR.locator('input').nth(1).fill(PASS); cardR.locator('input').nth(2).fill(APP); p.click('text=Show what there is'); p.wait_for_selector('.tree'); t = p.inner_text('.tree'); op, n, a, c, h = rrq[0]
    ok('RadioReference: county, state and agencies', all(x in t for x in ('Public Safety', 'Fire & rescue', 'Big Airport', 'State Railroads', 'All of Somewhere')) and 'Café County' in cardR.inner_text(), t); ok('   the login arrives as typed', a == {'username': USER, 'password': PASS, 'appKey': APP, 'version': '18', 'style': 'doc'}, a); ok('   the question is as they describe it', c.tag == '{http://api.radioreference.com/soap2}getZipcodeInfo' and [e.tag for e in c] == ['zipcode', 'authInfo'] and h['SOAPAction'] == '"http://api.radioreference.com/soap2#getZipcodeInfo"' and [x[0] for x in rrq] == ['getZipcodeInfo', 'getCountyInfo', 'getStateInfo'], (c.tag, h))
    cardR.scroll_into_view_if_needed(); p.screenshot(path='/tmp/add3.png'); p.check('.tree label:has-text("Fire & rescue") input'); p.check('.tree label:has-text("Big Airport") input'); p.click('text=Get what is ticked'); p.wait_for_selector('.scroll'); ok('   only what was ticked is asked for', [x[:2] for x in rrq[3:]] == [('getMode', '0'), ('getAgencyInfo', '5'), ('getSubcatFreqs', '11'), ('getSubcatFreqs', '21')], [x[:2] for x in rrq]); r = rows(); ok('   shown with what and where', len(r) == 5 and any('Café dispatch' in x[-1] and 'Public Safety, Fire & rescue' in x[-1] for x in r), r); ok('   P25 says why not', 'this radio can’t do' in [x for x in r if x[1] == 'P25 ONE'][0][-1], r); p.screenshot(path='/tmp/add4.png')
    p.evaluate('empty();draw()'); p.click('.bar button.go'); dlg(); p.click('#db button.go'); p.wait_for_timeout(150); c = {x[0]: x for x in ch()}; ok('   right channels, all receive only', len(c) == 4 and all(x[7] for x in c.values()) and c['TOWER'][3] == 'AM' and c['FIRE 1'][4] and c['FIRE 1'][5:7] == ['127.3', ''] and c['FIRE 2'][5] == 'D023N' and c['FIRE D'][3] == 'DMR' and c['FIRE D'][8:] == [3, 1], c)
    mode['rr'] = 'no'; p.click('nav >> text=Add channels'); p.click('text=Show what there is'); d = dlg(); ok('   a wrong password: says what they say', 'Invalid Username or Password' in d, d); shut(); kept = open(f[0]).read(); ok('   the password isn’t kept, the rest is', PASS not in kept and 'made & up' in kept and APP in kept, kept)
    seen = b' '.join(args); ok('nothing secret is on a command line', len(args) > 3 and not any(x.encode() in seen for x in (TOKEN, PASS, APP, USER)), len(args))
    # files
    open(T + '/rb.csv', 'w').write('Callsign,"Frequency (MHz)","Input Frequency (MHz)","Offset (MHz)",Tone,City,County,State,Country,Landmark,Latitude,Longitude,ARES,RACES,SKYWARN,CANWARN,"AllStar Node","EchoLink Node","IRLP Node","WIRES-X Node",WIRES-X,"FM (analog)",ATV,DMR,"DMR Color Code","D-STAR Node","D-STAR Service",NXDN,"NXDN RAN",P25,"P25 NAC",TETRA,"System Fusion",M17,"Wide Area","PL Tone","TSQ Tone"\n'
        'AAA,146.94000,146.34000,-0.6,100.0,Near,C,S,US,Hill,40.76,-73.99,,,,,,,,,,Yes,,,,,,,,,,,,,,100.0,CSQ\nBBB,444.00000,449.00000,5,CSQ,Far,C,S,US,,44.0,-73.99,,,,,,,,,,,,Yes,4,,,,,,,,,,,CSQ,CSQ\n')
    open(T + '/rr.csv', 'w').write('"Frequency Output","Frequency Input","FCC Callsign",Agency/Category,Description,"Alpha Tag","PL Output Tone","PL Input Tone",Mode,"Class Station Code",Tag\n453.10000,458.10000,X,"Fire, all","Dispatch","FIRE 9","110.9 PL","123.0 PL",FMN,RM,"Fire Dispatch"\n161.55000,0.00000,,Rail,Yard,YARD,CSQ,,FMN,BM,Railroad\n')
    def give(n, b='.page >> text=Open their CSV file…'):
        with p.expect_file_chooser() as c: p.click(b)
        c.value.set_files(T + '/' + n)
    where('10001', 50); give('rb.csv'); p.wait_for_selector('.scroll'); ok('RepeaterBook file: only what is near, with miles', [r[1] for r in rows()] == ['AAA'] and 0.5 < float(rows()[0][6]) < 1.5, rows()); p.click('.bar >> text="Back"'); where('', 50); give('rb.csv'); p.wait_for_selector('.scroll'); ok('   without a place: all of it', len(rows()) == 2, rows()); p.click('.bar >> text="Back"')
    p.evaluate('empty();draw()'); give('rr.csv'); p.wait_for_selector('.scroll'); p.locator('.bar select').nth(0).wait_for(); p.click('.bar button.go'); dlg(); p.click('#db button.go'); p.wait_for_timeout(150); c = {x[0]: x for x in ch()}; ok('RadioReference file', c['FIRE 9'][1:8] == [453.1, 458.1, 'FM', True, '123.0', '', True] and c['YARD'][7], c)
    give('rr.csv', '.bar >> text=Import CSV'); p.wait_for_selector('.bar >> text="Back"'); ok('   also through Import CSV', len(rows()) == 2); p.click('.bar >> text="Back"'); open(T + '/x.csv', 'w').write('a,b\n1,2\n'); give('x.csv'); ok('another file: says what it takes', 'RadioReference' in dlg()); shut(); p.close(); s.kill(); s.wait()
    s, u = launch(KITSUNE_RB='http://127.0.0.1:1/', KITSUNE_RR='http://127.0.0.1:1/'); p = page('rt890', u); ok('after closing: token and names are still there, the password isn’t', p.evaluate('[FIND.keys.rbtoken,FIND.keys.rruser,FIND.pass]') == [TOKEN, USER, ''], p.evaluate('FIND.keys')); where('10001'); p.click('text=Search RepeaterBook'); ok('without internet: says so', "Couldn't reach RepeaterBook" in dlg()); shut()
    p.set_viewport_size({'width': 640, 'height': 900}); ok('fits a narrow window', p.evaluate("document.documentElement.scrollWidth<=640&&document.querySelector('.page').scrollWidth<=document.querySelector('.page').clientWidth")); s.kill(); ok('no errors on the page', not errs, errs)
print('all ok' if not bad else f'{bad} BAD'); os._exit(bad > 0)
