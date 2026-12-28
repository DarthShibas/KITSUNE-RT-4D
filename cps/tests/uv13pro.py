# The UV-13 Pro in the program: files, editing, settings, cable, faults. uv13pro.py radio.img [another.img ...]
import subprocess,os,sys,time,shutil,json,base64
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__)); C=os.path.dirname(H); IMGS=[os.path.abspath(x) for x in sys.argv[1:]]; T='/tmp/t13'; shutil.rmtree(T,ignore_errors=True); os.makedirs(T); os.chdir(T)
rd=lambda f:open(f,'rb').read(); meta=lambda b:json.loads(base64.b64decode(b[0x8380+13:].lstrip(b'\0\1'))); a=rd(IMGS[0])[:0x8380]; bad=0
def ok(t,c,more=''): global bad; bad+=not c; print('ok  ' if c else 'BAD ',t,'' if c else more,flush=True)
def radio(n,mem,**env):
    open(n,'wb').write(mem); L=subprocess.Popen([sys.executable,H+'/radio_uv13pro.py',n,n+'.pty'],env={**os.environ,**env})
    while not os.path.exists(n+'.pty') or not rd(n+'.pty'): time.sleep(.05)
    return L,open(n+'.pty').read()
R={k:radio(k,m,**e) for k,m,e in [('good',a,{'DEAF':'1'}),('restart',a,{'RESTART':'1'}),('other',a,{'ID':'5RH     +L00000'}),('cut',a,{'CUT':'100'}),('dead',a,{'DEAF':'999'})]}
S=subprocess.Popen(['perl',C+'/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':':'.join(p for _,p in R.values()),'KITSUNE_STORE':T+'/store','KITSUNE_UPDATES':T+'/upd','KITSUNE_FROM':'http://127.0.0.1:9/'},stdout=subprocess.PIPE,text=True); url=S.stdout.readline().strip()
import atexit; atexit.register(lambda:(S.kill(),[L.kill() for L,_ in R.values()]))
with sync_playwright() as P:
    b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1240,'height':860}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(url); pg.select_option('#radio','uv13pro')
    img=lambda:bytes(pg.evaluate('Array.from(img)')); built=lambda:bytes(pg.evaluate("(async()=>Array.from(new Uint8Array(await new Blob(R.build(img)).arrayBuffer())))()"))
    def fin():
        pg.wait_for_selector('dialog >> text=/^(Done|OK|Close)$/',timeout=120000); r=pg.inner_text('#dlg'); pg.click('dialog button.go'); return r
    def cable(what,k):
        pg.evaluate('dirty=false'); pg.click('header >> text='+what); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue')
    def openf(f):
        pg.evaluate('dirty=false')
        with pg.expect_file_chooser() as c: pg.click('header >> text=Open…')
        c.value.set_files(f); pg.wait_for_timeout(500)
    for f in IMGS:
        openf(f); ok('opens a file',pg.locator('tbody tr').count()==1000 and img()==rd(f)[:0x8380]); print('    ',pg.inner_text('.bar span'))
        d=pg.evaluate("()=>{const s=img.slice();for(const i of all(R.nch,hasCh))setCh(i,getCh(i));const d=[];img.forEach((x,i)=>{if(x!==s[i])d.push(i.toString(16)+':'+s[i]+'>'+x)});img.set(s);return d}"); ok('set what get gave changes nothing',not d,d[:12]); ok('saves the same file',built()[:0x8380]==rd(f)[:0x8380] and meta(built())==meta(rd(f)),len(built()))
        d=pg.evaluate("all(R.nch,hasCh).filter(i=>typeof R.fit(getCh(i))==='string').length"); ok('every channel fits',d==0,d)
        n=pg.evaluate("(async()=>{const FILE=new Uint8Array(await new Blob(R.build(img)).arrayBuffer());return RADIOS.filter(r=>r!==R&&(r.parse(new Uint8Array(img))||r.parse(FILE))).map(r=>r.id)})()"); ok('no other radio takes the file',n==[],n)
    openf(IMGS[0]); t=time.time(); cable('Read radio','good'); pg.wait_for_selector('#dlg',state='hidden',timeout=60000); ok('read exactly, %.1f s'%(time.time()-t),img()==a)
    pg.evaluate("""()=>{const F=free(R.nch,hasCh);window.F=F;setCh(F,{name:'NEW CHANNEL1',rx:14658000,tx:14598000,perm:0,mode:'FM',narrow:true,rxt:'D645I',txt:'100.0',high:false,mid:true,scan:true,busy:true});const c=getCh(1);c.perm=1;setCh(1,c);R.swapCh(0,2);R.delCh(3);touch();draw()}""")
    print('    ',pg.evaluate("getCh(F)")); pg.click('nav >> text=Settings'); lab=pg.locator('.set label').all_inner_texts(); print('    ',lab)
    pg.get_by_label('Squelch').select_option('2'); pg.get_by_label('Time limit',exact=True).select_option('12'); pg.get_by_label('Roger beep').check(); pg.get_by_label('Side B shows',exact=True).select_option('1'); pg.get_by_label('Line 2').fill('HELLO'); pg.get_by_label('Line 2').press('Tab'); pg.screenshot(path='settings.png')
    for l in lab[:]:
        if l=='Startup beep': continue	# there is no switch for it, the line says so
        assert pg.get_by_label(l,exact=True).count()==1,l
    w=img(); open('edited.img','wb').write(built()); ch=[i for i in range(0x8000,0x8380) if w[i]!=a[i]]; print('     changed bytes behind the channels:',[(hex(i),a[i],w[i]) for i in ch]); ok('only what was set',all(0x8040<=i<0x8080 or 0x8360<=i<0x836c for i in ch))
    for k in ('good','restart'):
        cable('Write radio',k); r=fin(); ok('written and checked: '+k,'without a difference' in r,r); ok('the radio holds what was edited: '+k,rd(k+'.out')==w); l=open(k+'.log').read(); ok('in order: '+k,'out of order' not in l and 'unexpected' not in l and 'bad' not in l,l[:300])
        cable('Write radio',k); r=fin(); ok('a second time there is nothing to write','Nothing to write' in r,r)
    cable('Write radio','other'); r=fin(); ok('another radio is left alone','calls itself “5RH' in r and '01 36 01 74' in r and not os.path.exists('other.out'),r)
    cable('Write radio','cut'); r=fin(); ok('a write that breaks off is said','incomplete' in r,r); time.sleep(.5)
    cable('Write radio','cut'); r=fin(); ok('and repeated','without a difference' in r and rd('cut.out')==w,r)
    cable('Read radio','dead'); r=fin(); ok('no answer','No answer' in r,r)
    ok('backups of what was there',any(rd('store/'+f)[:0x8380]==a for f in os.listdir('store')),os.listdir('store'))
    # a list of channels alone must not touch the settings
    pg.evaluate("()=>{empty();setCh(0,{...newCh(),name:'ONE'});touch();draw()}"); pg.click('nav >> text=Settings'); ok('no settings in an empty file','no radio settings' in pg.inner_text('.page')); cable('Write radio','good'); r=fin(); e=rd('good.out'); ok('the settings stay with a new list','without a difference' in r and e[0x7d00:]==w[0x7d00:] and e[32:0x7d00]==b'\xff'*(0x7d00-32),r)
    pg.click('nav >> text=Firmware'); pg.screenshot(path='fw.png'); ok('no install button',pg.locator('main button',has_text='Install').count()==0); pg.click('text=Back up 33 KB'); pg.locator('#dx select').select_option(R['good'][1]); pg.click('dialog >> text=Continue'); r=fin(); ok('full backup','Backup complete' in r,r); f=[x for x in os.listdir('store') if 'full' in x]; ok('it opens',(openf('store/'+f[0]),img()==e)[1])
    def check(sel,k):
        pg.evaluate('dirty=false'); pg.select_option('#radio',sel); pg.click('nav >> text=Firmware'); pg.click('text=/^Check radio$/'); pg.locator('#dx select').select_option(R[k][1]); pg.click('dialog >> text=Continue');
        t=time.time()
        while pg.inner_text('#dt') not in ('The right radio','Another radio','No radio answered') and time.time()-t<60: pg.wait_for_timeout(200)
        r=pg.inner_text('#dlg'); pg.click('#db button:first-child'); return r
    r=check('uv13pro','good'); ok('check radio','The right radio' in r and 'Install' not in r,r); r=check('uv13pro','other'); ok('check finds another one','No radio answered' in r,r); r=check('uv60d','good'); ok('and from another page','cable is a UV-13 Pro' in r,r); pg.select_option('#radio','uv13pro')
    openf(IMGS[0]); pg.click('nav >> text=Channels'); pg.click('tr[data-i="1"]'); pg.screenshot(path='ch.png')
    for r in pg.evaluate("RADIOS.map(r=>r.id)"):
        pg.select_option('#radio',r)
        for t in pg.locator('nav button').all_inner_texts(): pg.click(f'nav >> text="{t}"')
        if r!='uv13pro': pg.evaluate("empty();draw()"); ok('copies to the '+r,pg.evaluate("()=>{const u=RADIOS.find(r=>r.id==='uv13pro'),L=inDoc(u,()=>all(u.nch,hasCh).map(getCh));return L.filter(c=>typeof R.fit({...c,contact:-1,group:-1})!=='string').length}")>0); pg.evaluate("img=null;dirty=false")
    ok('no page errors',not errs,errs)
S.kill(); [L.kill() for L,_ in R.values()]; print('all good' if not bad else f'{bad} BAD'); sys.exit(bad)
