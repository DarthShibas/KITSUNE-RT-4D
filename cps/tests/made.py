# Made-up radio memories for the emulators, without anybody's data: made.py rt4d|rt890|uv13pro|rt900bt|uv9px|uv980p|tdm8s out.bin. A few channels, a zone, plausible settings.
# The RT-752's is fixture.py in MIKA-RT-752, the UV60D's comes from uv60d_keys.py. Start the firmware once with it before other tests
import base64, os, subprocess, sys
from playwright.sync_api import sync_playwright
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K, OUT = sys.argv[1:3]
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_UPDATES': '/tmp/kmade'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
JS = """async k=>{use(RADIOS.find(r=>r.id===k));empty();[14652000,14694000,44600000,46256250,14600000,44900000].forEach((f,i)=>setCh(i,{...newCh(),name:'Test '+(i+1),rx:f,tx:f}));if(k==='rt4d')R.picker('Local').done([0,2,4]);
 if(k==='tdm8s'){empty();for(let i=0;i<22;i++){const f=i<7?46256250+i*2500:i<14?46756250+(i-7)*2500:46255000+(i-14)*2500;setCh(i,{...newCh(),rx:f,tx:f,narrow:true,high:i<7||i>13,txt:i===3?'100.0':'',rxt:i===3?'100.0':''});img[16*i+12]&=0xfd}
  img.fill(0,0x160,0x2b0);img.set([1,0,0,0,1,0,1,1,1],0x2b0);img.set([3,3,3,2],0x2c0);for(let a=0x370;a<0x3e0;a++)img[a]=a*7&127}
 if(k==='uv13pro')img.fill(0,0x8040,0x8380);if(k==='rt900bt'){img.fill(0,0x8000,0x8040);img.fill(0,0x9000,0x9040);img.set([4,1,0,5,1,4,1,0],0x9000);img.set([4,5,7,0],0x902a);img.fill(255,0xa000,0xa140);img.set([1,2,3],0xa000);for(let a=0xf000;a<0xf240;a++)img[a]=a*7&255;img.set([1,1,0x36,1,0x80,1,4,0,5,0x20,1,2,0,2,0x60,255,1,3,0x30,4,0],0xf230)}if(k==='uv9px'){const T=(a,t)=>[...t].forEach((c,i)=>img[a+i]=c.charCodeAt(0)),W=(a,L)=>L.forEach((v,i)=>{img[a+2*i]=v>>8;img[a+2*i+1]=v&255});img.fill(0xa6,0,0x740);T(0x40,'000000');img.fill(255,0x46,0x48);T(0x48,'000000');img.fill(255,0x4e,0x50);T(0x50,'UV9PX+    ');W(0x60,[1080,1800,4000,5120,3500,3990,7000,9860,2190,2500,1360,1740,4000,5120,1360,1740]);
  W(0x740,[...Array(20).keys()].map(i=>881+10*i));[0x780,0x800].forEach(a=>img.set([0,0xdf,0x92,0x60,0,0,0xea,0x60,3,0xe8,0,0,3,0xd0,1,0],a));[0x790,0x810].forEach(a=>img.set([2,0xa8,0x8a,0xc0,0,0,0,0,0,0,0,0,3,0xd0,0,0],a));img.set([2,0x16,0xe,0xc0,0,0,0,0,0,0,0,0,3,0xc1,0,0],0x820);img.set([4,0x2c,0x1d,0x80,0,0,0,0,0,0,0,0,3,0xc1,0,0],0x830);img.set([1,0x55,8,0xb0,0,0,0,0,0,0,0,0,3,0xd0,0,0],0x840);
  img.set([3,0,1,0,0,5,0,1,1,1,2,5,5,5,5,5],0x860);img.set([3,0,2,0,0,5,1,1,1,0,2,5,5,5,5,5],0x870);img.set([1,1,0,0,0,255,1,1,0,0,255,3,1,2,0,0,11,5,0,1,2,0,0,2,3,0,0,0,30,1,0,0,1,1,0,0,0,1,0,0,0,1,0,0,0,0,1,10,4,56,38,122,5,80,20,0,0,0,0,0,1,1,0,0],0x880);
  img.set([1,10,1,12,240,240,255,255],0x8c0);img.set([0,0,0,0,0,0,255,255],0x8d0);W(0x8e0,[20,40,20,60,20,80,30,90]);T(0x8f0,'A MADE UP RADIO ');T(0x930,'000000');T(0x938,'B4_PX3.5');W(0x940,Array(20).fill(0).map((_,i)=>i&1?999:1));img.fill(0,0x970,0x9c0);T(0x970,'GROUP 1');for(let i=0;i<20;i++){img.set([1,Math.floor((i+1)/10)||10,(i+1)%10||10,12,240,240,0,0],0x7400+8*i);T(0x74a0+8*i,'U '+(101+i));img[0x74a5+8*i]=0}img[0x7600]=2}
 if(k==='uv980p'){const B=(a,L)=>L.forEach((h,i)=>img.set(h.match(/../g).map(x=>parseInt(x,16)),a+h.length/2*i)),T=(a,t)=>[...t].forEach((c,i)=>img[a+i]=c.charCodeAt(0)),W=(a,L)=>L.forEach((v,i)=>{img[a+2*i]=v>>8;img[a+2*i+1]=v&255});img.fill(0xa6,0,0x4c);B(0x4c,['00000020']);img.set([0x1d,0x11,0x14,0x15,0x50,0x50,0x50,0x50],0x50);img.fill(0xa6,0x58,0x60);
  B(0x60,'1080 1790 4000 4790 0260 0290 0500 0530 3200 3990 7000 9850 1360 1740 4000 4790 0260 0290 0500 0530 1360 1740'.split(' '));img.fill(0xa6,0x90,0x740);W(0x740,[...Array(20).keys()].map(i=>8810+100*i));
  ['14652000','44600000','02960000','05252500','35000000','85500000','14694000'].forEach((h,k)=>{B(0x830+16*k,[h]);img.fill(0,0x834+16*k,0x840+16*k);img[0x83c+16*k]=8;img[0x83d+16*k]=0x18});
  img.fill(0,0x8a0,0x8f4);B(0x8a1,['0010']);B(0x8a4,['0020']);B(0x8a6,['0010']);for(const[a,v]of[[0x8ac,1],[0x8ae,3],[0x8b2,3],[0x8b3,5],[0x8b5,2],[0x8b7,1],[0x8b8,3],[0x8bb,1],[0x8bf,1],[0x8c0,1],[0x8c5,1],[0x8c6,3],[0x8c7,2],[0x8c9,4],[0x8ca,4],[0x8cb,4],[0x8cc,3],[0x8d4,1],[0x8d5,1],[0x8d8,1],[0x8da,1],[0x8dc,1],[0x8dd,1],[0x8f0,9],[0x8f1,3],[0x8f2,8],[0x8f3,20]])img[a]=v;for(const a of[0x8e0,0x8e4,0x8e8,0x8ec])B(a,['123ccc']);img.set([0x23,0x46,3,1,0,0,3,0xe8],0x900);
  W(0x940,Array(20).fill(0).map((_,i)=>i&1?999:1));for(let i=0;i<10;i++)T(0x970+8*i,'PPPPPPPP');T(0x970,'GROUP 01')}
 const f=k==='uv13pro'||k==='rt900bt'||k==='uv9px'||k==='uv980p'||k==='tdm8s'?new Uint8Array(await new Blob(R.build(img)).arrayBuffer()):img;
 let s='';for(const x of f)s+=String.fromCharCode(x);dirty=false;return btoa(s)}"""
try:
    with sync_playwright() as P: b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page(); g.goto(url); g.wait_for_selector('.empty'); d = bytearray(base64.b64decode(g.evaluate(JS, K))); b.close()
finally: S.kill()
if K == 'rt4d':  # where the radio has what a file has: see fromDump in rt4d.js. DTCN marks the settings page
    m = bytearray(b'\xff' * (16 << 20)); m[0x4000:0x10000] = d[0x1000:0xd000]; m[0x5c000:0x6c000] = d[0xd000:0x1d000]; m[0x7c000:0x7f000] = d[0x1d000:0x20000]; m[0x1c000:0x3c000] = d[0x23000:0x43000]; m[0x2ffc:0x3000] = b'DTCN'
elif K in ('uv13pro', 'rt900bt', 'uv9px', 'uv980p', 'tdm8s'): m = d  # a CHIRP file, notes included
else:
    d[:0x60] = b'MADE UP'.ljust(16) + b'\0' * 16 + b'TEST'.ljust(16) + bytes([0x82, 0x32, 0x40, 6, 0, 12, 0x33, 0xe8, 3, 0, 0, 0x06, 0, 0, 2, 0]) + b'\0' * 32; d[0x37:0x39] = (1000).to_bytes(2, 'little')
    m = bytearray(b'\xff' * (4 << 20)); m[0x3bf000:0x3c0000] = b'\x9a' + b'\x40' * 0xfff; m[0x3c1000:0x3cb000] = d
open(OUT, 'wb').write(m)
