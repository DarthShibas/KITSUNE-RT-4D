# RT-752: full backup, install over the other firmware, channels, and back. e752.py EMU_DIR CPS_DIR mcu128k.bin spi4m.bin mika.bin
import subprocess, time, os, sys, glob, shutil
from playwright.sync_api import sync_playwright
D, CPS, MCU, SPI, NEW = sys.argv[1:6]; os.chdir(D)
def emu(mcu, spi, tag):
    if os.path.exists('pty.name'): os.remove('pty.name')
    p = subprocess.Popen(['./emu', mcu, spi], stdin=subprocess.PIPE, stdout=open(tag + '.txt', 'w'), text=True)
    p.stdin.write(f'adc 8 3050\nrun 3000\nidle 4\npty\nrun 6000\nshot {tag}.ppm\nsave {tag}.mcu {tag}.spi\nstat\n'); p.stdin.close()
    while not os.path.exists('pty.name'): time.sleep(.1)
    time.sleep(.3); return p, open('pty.name').read()
bk = '/tmp/kbk752'; shutil.rmtree(bk, ignore_errors=True)
def session(mcu, spi, tag, work):
    r, pt = emu(mcu, spi, tag)
    s = subprocess.Popen(['perl', CPS + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': pt, 'KITSUNE_STORE': bk}, stdout=subprocess.PIPE, text=True); url = s.stdout.readline().strip()
    with sync_playwright() as P:
        b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = b.new_page(viewport={'width': 1240, 'height': 760}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.goto(url); pg.select_option('#radio', 'rt752'); t = time.time(); work(pg); print(tag, '%.0fs' % (time.time() - t), 'errors', errs); pg.evaluate("dirty=false;keep()"); b.close()
    r.wait(); s.kill(); print('  ', open(tag + '.txt').read()[-260:].replace('\n', ' | '))
def finish(pg, ms=900000):
    pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/', timeout=ms); print('  ', pg.inner_text('#dlg')[:230].replace('\n', ' | ')); pg.click('dialog button.go')
def backup(pg): pg.click('nav >> text=Firmware'); pg.click('text=/^Back up/'); pg.click('dialog >> text=Continue'); finish(pg)
def install(pg): pg.click('nav >> text=Firmware'); pg.click('button:has-text("Install MIKA v0.3")'); pg.click('dialog >> text=Continue'); finish(pg)
def chans(pg):
    pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('tbody tr', timeout=120000); print('  ', pg.inner_text('.bar span'), pg.evaluate("JSON.stringify([0,9,250].map(i=>{const c=getCh(i);return[c.name,c.rx,c.tx,c.rxt,c.txt,c.narrow,c.high,c.perm]}))"))
    pg.evaluate("()=>{const c=getCh(1);c.name='CPS TEST';c.txt='D023I';c.perm=1;c.high=false;c.mid=true;setCh(1,c);setCh(499,{name:'LAST',rx:15500000,tx:15500000,perm:1,mode:'FM',narrow:false,rxt:'',txt:'100.0',high:true,scan:true});touch();draw()}"); pg.wait_for_timeout(300); pg.screenshot(path='cps.png')
    pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); finish(pg)
def back(pg):
    f = glob.glob(bk + '/**/*full backup*', recursive=True)[0]; pg.click('nav >> text=Firmware')
    with pg.expect_file_chooser() as fc: pg.click('text=Install another .bin')
    fc.value.set_files(f); pg.click('dialog >> text=Continue'); finish(pg)
rd = lambda f: open(f, 'rb').read()
if os.environ.get('BACKUP', '1') == '1':
    session(MCU, SPI, 'e0', backup); f = rd(glob.glob(bk + '/**/*full backup*', recursive=True)[0]); print('backup is exact:', f[:0x20000] == rd(MCU), f[0x41000:0x100000] == rd(SPI)[0x1000:0xC0000], f[0x120000:] == rd(SPI)[0xE0000:])
session(MCU, SPI, 'e1', install); m = rd('e1.mcu'); print('installed exactly:', m[0x2000:] == rd(NEW), ' loader untouched:', m[:0x1400] == rd(MCU)[:0x1400], ' flash outside sector 0 unchanged:', rd('e1.spi')[0x1000:0x3f0000] == rd(SPI)[0x1000:0x3f0000])
session('e1.mcu', 'e1.spi', 'e2', chans); a, c = rd('e1.spi'), rd('e2.spi'); d = [i for i in range(0x1000, 0x3f0000) if a[i] != c[i]]; print('bytes changed only in channel slots:', sorted({i // 32 * 32 for i in d}) <= [0x8020, 0xBF20, 0xBF40, 0xBF60], [hex(x) for x in sorted({i // 32 * 32 for i in d})])
if os.environ.get('BACKUP', '1') == '1': session('e2.mcu', 'e2.spi', 'e3', back); print('old firmware is back, bit for bit:', rd('e3.mcu') == rd(MCU))
