# RT-4D with KITSUNE v2.26: the page, the helper and the emulated radio: read, change settings and a channel, write, check
import subprocess,time,os,sys
from playwright.sync_api import sync_playwright
W,EMU,FW,FLASH=sys.argv[1:5]; CPS=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); os.chdir(W)
def emu(after):
    if os.path.exists('pty.name'): os.remove('pty.name')
    p=subprocess.Popen([EMU,FW,FLASH],stdin=subprocess.PIPE,stdout=open('l.txt','w'),text=True); p.stdin.write('run 6000\npty\n'+after); p.stdin.close()
    while not os.path.exists('pty.name'): time.sleep(.2)
    time.sleep(.5); return p,open('pty.name').read()
r,pt=emu('run 14000\nshot e_home.ppm\nkey F2 80 900\nkey 1 80 900\nshot e_basic.ppm\nkey EXIT 80 900\nkey 2 80 900\nshot e_keys.ppm\nstat\nsavesf after.bin\n')
s=subprocess.Popen(['perl',CPS+'/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':pt,'KITSUNE_STORE':W+'/bk'},stdout=subprocess.PIPE,text=True); url=s.stdout.readline().strip()
with sync_playwright() as P:
    b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1240,'height':860}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    pg.goto(url); pg.select_option('#radio','rt4d'); print(pg.inner_text('#ver'),pg.locator('nav button, [role=tab]').all_inner_texts())
    pg.click('header >> text=Read radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('tbody tr',timeout=200000); print('read',pg.inner_text('.bar span'))
    pg.click('[role=tab] >> text=Settings'); pg.screenshot(path='e1.png'); print([x for x in pg.locator('.set label').all_inner_texts()]); assert pg.locator('text=needs KITSUNE').count()==0
    pg.get_by_label('Channels show').select_option('1'); pg.get_by_label('Brightness').select_option('70'); pg.get_by_label('Dual watch',exact=True).check(); pg.get_by_label('Busy lock').select_option('1'); pg.get_by_label('Squelch').select_option('6'); pg.get_by_label('Your DMR ID').fill('3100005'); pg.get_by_label('Your DMR ID').press('Tab')
    pg.screenshot(path='e2.png',full_page=False)
    pg.click('[role=tab] >> text=Buttons'); pg.get_by_label('Side key 2, lower, pressed').select_option('4'); pg.get_by_label('1, held',exact=True).select_option('7'); pg.wait_for_timeout(4800); pg.screenshot(path='e4.png')
    pg.click('[role=tab] >> text=Channels'); pg.click('tbody tr:nth-child(1)'); i=pg.locator('aside input').first; i.fill('2M SIMPLEX'); i.press('Tab')
    with pg.expect_download() as d: pg.click('header >> text=Save')
    d.value.save_as('with.4rdmf'); print('file',os.path.getsize('with.4rdmf'))
    pg.click('[role=tab] >> text=Settings')
    with pg.expect_download() as d: pg.click('text=Save without settings')
    d.value.save_as('plain.4rdmf'); print('plain',os.path.getsize('plain.4rdmf'),d.value.suggested_filename)
    pg.click('header >> text=Write radio'); pg.click('dialog >> text=Continue'); pg.wait_for_selector('dialog >> text=/^(Done|OK)$/',timeout=400000); print(pg.inner_text('#dlg')); pg.click('dialog button.go')
    for f in ('with.4rdmf','plain.4rdmf'):
        with pg.expect_file_chooser() as c: pg.click('header >> text=Open…')
        c.value.set_files(f); pg.wait_for_timeout(500); pg.click('[role=tab] >> text=Settings'); print(f,'settings' if pg.locator('h2:text-is("Transmitting")').count() else 'none', pg.locator('.set p').first.inner_text()[:90] if f[0]=='p' else pg.get_by_label('Squelch').input_value())
    for t in pg.locator('[role=tab]').all_inner_texts(): pg.click(f'[role=tab] >> text="{t}"')
    pg.screenshot(path='e3.png')
    for x in ('rt890','rt752'): pg.select_option('#radio',x)
    print('errors',errs); pg.close(); b.close()
r.wait(); print(open('l.txt').read()); s.kill()
