# FM stations as CSV from every radio into every other, and what Import CSV does with other files. fmcsv.py; needs no radio and no files
import os, subprocess, sys
from playwright.sync_api import sync_playwright
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = 0
def ok(t, c, x=''): global bad; bad += not c; print('ok  ' if c else 'BAD ', t, '' if c else x, flush=True)
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_UPDATES': '/tmp/kfm'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
# the empty images of these two get the marks that KITSUNE v2.6 (KFML) and MIKA v1.9 (a settings block of revision 5) leave in the memory
READY = {'rt4d': "()=>{[...'KFML'].forEach((c,i)=>img[0x43900+i]=c.charCodeAt(0));draw()}", 'rt752': "()=>{wr32(33120,0x4d4b3739);img[33120+41]=5;draw()}"}
with sync_playwright() as P:
    b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 760}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.wait_for_timeout(500)
    # the page of each radio with its own list, whatever version the empty image stands for
    pg.evaluate("()=>{window.LAST=null;const o=fmpage;fmpage=(m,S)=>{LAST=S;o(m,S)}}")
    def show(r):
        pg.evaluate("()=>{dirty=false;for(const r of RADIOS)if(r.doc)r.doc.dirty=false}"); pg.select_option('#radio', r); pg.evaluate("()=>{empty();draw()}"); pg.click('nav >> text=FM memory')
        if r in READY: pg.evaluate(READY[r])
        if not pg.locator('text=Import CSV').count(): return False
        pg.evaluate("()=>{LAST.first();for(let i=0;i<LAST.n;i++)fmDel(LAST,i);touch();draw()}"); return True
    rows = lambda: pg.evaluate("()=>fmAll(LAST).map(i=>[fmName(LAST,i),(fmGet(LAST,i)/10).toFixed(1)])")
    def imp(text, press=None, name='x.csv'):
        with pg.expect_file_chooser() as f: pg.click('.bar >> text=Import CSV')
        f.value.set_files({'name': name, 'mimeType': 'text/csv', 'buffer': text.encode()}); pg.wait_for_timeout(250); t = pg.inner_text('#dlg') if pg.is_visible('#dlg') else ''
        if press: pg.click(f'dialog >> text=/^{press}$/'); pg.wait_for_timeout(150)
        return t
    def exp():
        with pg.expect_download() as d: pg.click('.bar >> text=Export CSV')
        return open(d.value.path(), encoding='utf-8', newline='').read(), d.value.suggested_filename
    LIST = [['Rock, "101"', '101.3'], ['Classic FM', '87.5'], ['Top', '108.0'], ['A B', '99.9']]; TEXT = 'Station,MHz\r\n"Rock, ""101""",101.3\r\nClassic FM,87.5\r\nTop,108.0\r\nA B,99.9\r\n'
    WANT = [['Rock, "101', '101.3']] + LIST[1:]; ids = pg.evaluate("RADIOS.filter(r=>r.tabs['FM memory']&&!['uv9px','uv980p','qrz1'].includes(r.id)).map(r=>r.id)"); files = {}
    for r in ids:
        if not show(r): ok(f'{r}: has the FM memory page', False); continue
        t = imp(TEXT, 'Import'); ok(f'{r}: into an empty list, says that a name is cut', rows() == WANT and '1 name is longer' in t, (rows(), t)); files[r], fn = exp(); ok(f'{r}: file name', fn.endswith(' FM stations.csv'), fn)
        pg.click('text=New station'); before = rows(); ok(f'{r}: undo', pg.click('.bar >> text=Undo') is None and rows() == WANT, rows())
    ok('all radios write the same file', len(set(files.values())) == 1, files)
    for a in files:
        for r in files:
            if a != r: show(r); imp(files[a]); ok(f'{a} to {r}: the same list', rows() == WANT, rows())
    for w in ('uv9px', 'uv980p', 'qrz1'): show(w); t = imp(files['rt890'], 'Import'); ok(w + ', which keeps no names: the frequencies', [x[1] for x in rows()] == [x[1] for x in WANT] and 'no names' in t, (rows(), t))
    show('rt890'); imp(files['rt890']); t = imp('Station,MHz\nNew one,95.1\nAgain,87.5\n', 'Add'); ok('add keeps what is there and adds only new ones', rows() == WANT + [['New one', '95.1']] and 'Add: 1 new,' in t, (rows(), t)); pg.screenshot(path='/tmp/fmcsv.png')
    imp('Station,MHz\nOnly,95.1\n', 'Cancel'); ok('cancel changes nothing', len(rows()) == 5); imp('Station,MHz\nOnly,95.1\n', 'Replace'); ok('replace', rows() == [['Only', '95.1']], rows()); pg.click('.bar >> text=Undo'); ok('undo brings the list back', len(rows()) == 5)
    show('rt890'); n = pg.evaluate('LAST.n'); many = 'MHz,Name\n' + ''.join(f'{88 + i / 5:.1f},S{i}\n' for i in range(n + 10)); t = imp(many, 'Import'); ok('too many: the first ones', len(rows()) == n and f'first {n} fit' in t and rows()[0] == ['S0', '88.0'], t)
    imp('Station,MHz\nX,107.9\n', 'Add'); ok('a full list stays', len(rows()) == n)
    show('rt890'); t = imp('Name,Frequency\nkHz,101300\nHz,99900000\nWeather,162.55\nNone,\nTwice,101.3\n,90.3\n', 'Import'); ok('kHz, Hz, wrong ones, twice, no name', rows() == [['kHz', '101.3'], ['Hz', '99.9'], ['Station 3', '90.3']] and 'line 4, 5' in t, (rows(), t))
    show('rt890'); t = imp('Slot,Name,Receive,Transmit\n1,A,146.52,146.52\n', 'OK'); ok('a list of channels is refused', 'Channels page' in t and rows() == [], t); t = imp('', 'OK'); ok('an empty file is refused', 'Not a list' in t)
    ok('no page errors', not errs, errs); b.close()
S.kill(); print('failed:', bad); sys.exit(bad > 0)
