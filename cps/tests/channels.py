import subprocess,os,time
from playwright.sync_api import sync_playwright
s=subprocess.Popen(['perl','res/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':''},stdout=subprocess.PIPE,text=True); url=s.stdout.readline().strip()
N="(l=>l.map(i=>hasCh(i)?getCh(i).name:null))"
with sync_playwright() as P:
    b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1300,'height':800}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(url)
    for radio,f in(('rt752','/tmp/r752.img'),('rt4d','../emu/user.4rdmf'),('rt890','/home/claude/emu/user3.updat')):
        pg.select_option('#radio',radio)
        with pg.expect_file_chooser() as c: pg.click('header >> text=Open…')
        c.value.set_files(f); pg.wait_for_selector('tbody tr')
        n=lambda l:pg.evaluate(N+'(%s)'%l)
        base=pg.evaluate('Array.from(img)'); al=pg.evaluate('all(R.nch,hasCh).length')
        print(radio,'rows',pg.locator('tbody tr').count(),'nch',pg.evaluate('R.nch'),'used',al,pg.inner_text('.bar span'),'draw ms',pg.evaluate("(()=>{const t=performance.now();draw();return Math.round(performance.now()-t)})()"))
        sets=lambda:pg.evaluate("R.sets().map(z=>z.name+':'+z.m.map(i=>getCh(i).name).sort().join())")
        z0=sets(); row=lambda i:pg.locator(f'tr[data-i="{i}"]')
        print(' before',n('[0,1,2,3,4,5,6,7]'))
        row(1).click(); row(3).click(modifiers=['Shift']); print(' marked',pg.evaluate('marked()'),pg.inner_text('aside h2'))
        if radio=='rt4d': pg.screenshot(path='c1.png')
        t=time.time(); row(1).drag_to(row(6),target_position={'x':200,'y':25}); print(' drag 2-4 below 7',n('[0,1,2,3,4,5,6,7]'),pg.evaluate('marked()'),'sets kept',sets()==z0,round(time.time()-t,2),'s')
        pg.click('text=Move up'); print(' up',n('[0,1,2,3,4,5,6,7]'))
        pg.click('.bar >> text=Undo'); pg.click('.bar >> text=Undo'); print(' undone',pg.evaluate('Array.from(img)')==base)
        emp=pg.evaluate("(()=>{for(let i=R.nch-5;i>0;i--)if(!hasCh(i)&&!hasCh(i+1)&&!hasCh(i+2))return i})()")
        row(0).click(); row(2).click(modifiers=['Control']); pg.click('aside >> text=Move to slot…'); pg.fill('dialog input',str(emp+1)); pg.click('dialog button.go'); print(' to empty',emp,n(f'[{emp},{emp+1},0,1,2,3]'),'sets kept',sets()==z0)
        t=pg.evaluate("(()=>{const t=performance.now();arrange(marked(),0);return Math.round(performance.now()-t)})()"); print(' far move ms',t,n('[0,1,2,3]'),'sets kept',sets()==z0,'count',pg.evaluate('all(R.nch,hasCh).length')==al)
        pg.keyboard.press('Control+z'); pg.keyboard.press('Control+z'); print(' undone',pg.evaluate('Array.from(img)')==base)
        row(4).click(); row(9).click(modifiers=['Shift']); pg.click('aside >> text=/^Delete/'); print(' ',pg.inner_text('#dlg').replace('\n',' ')[:140]); pg.click('dialog button.del'); print(' deleted',n('[3,4,5,9,10]'),pg.evaluate('all(R.nch,hasCh).length'))
        row(5).click(); print(' ',pg.inner_text('aside h2')); 
        if radio=='rt890': pg.screenshot(path='c2.png')
        pg.click('text=New channel here'); print(' new',n('[5]')); pg.fill('.bar input[type=search]','GMRS'); print(' find',pg.locator('tbody tr').count()); pg.fill('.bar input[type=search]','')
        pg.evaluate("while(hist.length)undo()"); print(' undone',pg.evaluate('Array.from(img)')==base); pg.locator('thead input').click(); print(' all',pg.inner_text('aside h2')); pg.evaluate('dirty=false')
        if radio=='rt890': pg.click('nav >> text=FM memory'); pg.click('text=New station'); pg.screenshot(path='c3.png'); pg.evaluate('dirty=false')
    print('errors',errs); b.close()
s.kill()
