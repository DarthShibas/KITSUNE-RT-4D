# Made-up radio memories for the emulators, without anybody's data: made.py rt4d|rt890|uv13pro|rt900bt out.bin. A few channels, a zone, plausible settings.
# The RT-752's is fixture.py in MIKA-RT-752, the UV60D's comes from uv60d_keys.py. Start the firmware once with it before other tests
import base64, os, subprocess, sys
from playwright.sync_api import sync_playwright
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K, OUT = sys.argv[1:3]
S = subprocess.Popen(['perl', C + '/server.pl'], env={**os.environ, 'KITSUNE_NO_OPEN': '1', 'KITSUNE_PORTS': '', 'KITSUNE_UPDATES': '/tmp/kmade'}, stdout=subprocess.PIPE, text=True); url = S.stdout.readline().strip()
JS = """async k=>{use(RADIOS.find(r=>r.id===k));empty();[14652000,14694000,44600000,46256250,14600000,44900000].forEach((f,i)=>setCh(i,{...newCh(),name:'Test '+(i+1),rx:f,tx:f}));if(k==='rt4d')R.picker('Local').done([0,2,4]);
 if(k==='uv13pro')img.fill(0,0x8040,0x8380);if(k==='rt900bt'){img.fill(0,0x8000,0x8040);img.fill(0,0x9000,0x9040);img.set([4,1,0,5,1,4,1,0],0x9000);img.set([4,5,7,0],0x902a);img.fill(255,0xa000,0xa140);img.set([1,2,3],0xa000);for(let a=0xf000;a<0xf240;a++)img[a]=a*7&255;img.set([1,1,0x36,1,0x80,1,4,0,5,0x20,1,2,0,2,0x60,255,1,3,0x30,4,0],0xf230)}const f=k==='uv13pro'||k==='rt900bt'?new Uint8Array(await new Blob(R.build(img)).arrayBuffer()):img;
 let s='';for(const x of f)s+=String.fromCharCode(x);dirty=false;return btoa(s)}"""
try:
    with sync_playwright() as P: b = P.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page(); g.goto(url); g.wait_for_selector('.empty'); d = bytearray(base64.b64decode(g.evaluate(JS, K))); b.close()
finally: S.kill()
if K == 'rt4d':  # where the radio has what a file has: see fromDump in rt4d.js. DTCN marks the settings page
    m = bytearray(b'\xff' * (16 << 20)); m[0x4000:0x10000] = d[0x1000:0xd000]; m[0x5c000:0x6c000] = d[0xd000:0x1d000]; m[0x7c000:0x7f000] = d[0x1d000:0x20000]; m[0x1c000:0x3c000] = d[0x23000:0x43000]; m[0x2ffc:0x3000] = b'DTCN'
elif K in ('uv13pro', 'rt900bt'): m = d  # a CHIRP file, notes included
else:
    d[:0x60] = b'MADE UP'.ljust(16) + b'\0' * 16 + b'TEST'.ljust(16) + bytes([0x82, 0x32, 0x40, 6, 0, 12, 0x33, 0xe8, 3, 0, 0, 0x06, 0, 0, 2, 0]) + b'\0' * 32; d[0x37:0x39] = (1000).to_bytes(2, 'little')
    m = bytearray(b'\xff' * (4 << 20)); m[0x3bf000:0x3c0000] = b'\x9a' + b'\x40' * 0xfff; m[0x3c1000:0x3cb000] = d
open(OUT, 'wb').write(m)
