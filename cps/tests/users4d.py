# The user list: download, pack, look at what the firmware will find, and write to the emulated radio
import subprocess,os,sys,time,threading,http.server,struct
from playwright.sync_api import sync_playwright
W=os.getcwd(); CPS=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); FW,EMU,CSV,FLASH=sys.argv[1:5]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a): pass
w=http.server.ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=w.serve_forever,daemon=True).start()
for f in ('pty.name','ucache.csv'):
    if os.path.exists(f): os.remove(f)
p=subprocess.Popen([EMU,FW,FLASH],stdin=subprocess.PIPE,stdout=open('l.txt','w'),text=True)
p.stdin.write('run 6000\npty\nrun 14000\nkey UP 80 500\nkey UP 80 500\nkey UP 80 500\nkey UP 80 6000\nbb 59 02 00 01\n'+''.join(f'bb 06 02 60 02 00 00 00 09 {i}\nrun 900\nshot w_{n}.ppm\nbb 06 02 6F 00\nrun 6000\n' for n,i in enumerate(('03 10 00 02','02 19 00 01','09 99 99 99','01 02 30 01','03 10 00 03')))+'stat\nsavesf us.bin\n'); p.stdin.close()
while not os.path.exists('pty.name'): time.sleep(.2)
time.sleep(.5); pt=open('pty.name').read()
s=subprocess.Popen(['perl',CPS+'/server.pl'],env={**os.environ,'KITSUNE_NO_OPEN':'1','KITSUNE_PORTS':pt,'KITSUNE_STORE':W+'/bk','KITSUNE_USERS':W+'/ucache.csv','KITSUNE_USERURL':f'http://127.0.0.1:{w.server_port}/{CSV}','no_proxy':'127.0.0.1'},stdout=subprocess.PIPE,text=True); url=s.stdout.readline().strip()
with sync_playwright() as P:
    b=P.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=b.new_page(viewport={'width':1100,'height':640}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto(url); pg.select_option('#radio','rt4d'); pg.click('[role=tab] >> text=DMR users')
    t=time.time(); pg.click('text=Get the list from RadioID.net'); pg.wait_for_selector('text=/^Ready:/',timeout=120000); print(round(time.time()-t,1),'s',pg.inner_text('text=/^Ready:/')); pg.screenshot(path='us1.png')
    if len(sys.argv)>5:
        t=time.time(); pg.click('text=Write the list to the radio'); pg.click('dialog >> text=Continue'); time.sleep(8); pg.screenshot(path='us2.png'); pg.wait_for_selector('dialog >> text=/^(Done|OK)$/',timeout=1500000); print(round(time.time()-t),'s',pg.inner_text('#dlg')); pg.click('dialog button.go')
    print('errors',errs); b.close()
s.kill()
if len(sys.argv)>5: p.wait(400); print(open('l.txt').read()[-900:])
else: p.kill()
