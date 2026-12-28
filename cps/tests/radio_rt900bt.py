# An RT-900 BT with firmware V1.20P on a pseudo terminal, after what is published about its cable. radio_rt900bt.py memory.img namefile
# What is written counts only after E: then it starts again (BOOT seconds), and channel blocks that weren't sent are gone, as on a real one.
# DEAF=n: doesn't answer the first n times. CUT=n: stops answering at the nth block written, once. BANDS: another answer to F. LOSE=1: forgets one block
import os, pty, select, sys, termios, time, tty
F, NAME = sys.argv[1:3]; img = bytearray(open(F, 'rb').read()[:0xf280]); E = lambda k, d='0': os.environ.get(k, d)
q = img[0xf231:0xf235] + img[0xf236:0xf23a] + img[0xf23b:0xf23f] + img[0xf240:0xf244]; BANDS = bytes.fromhex(E('BANDS', bytes(q).hex())); HI = b'PROGRAMBT80U'; GO = b'SEND \x01\x01' + bytes(18)
OK = {*range(0, 0x7d00, 64), 0x8000, 0x9000, *range(0xa000, 0xa140, 64)}
def mix(b): return bytes(x if k == 32 or x in (0, 255, k, k ^ 255) else x ^ k for x, k in ((x, b'CO 7'[i % 4]) for i, x in enumerate(b)))
m, s = pty.openpty(); tty.setraw(s); log = open(F + '.log', 'w'); buf = b''; on = 0; new = {}; deaf = int(E('DEAF')); cut = int(E('CUT')); lose = int(E('LOSE')); last = -1; open(NAME, 'w').write(os.ttyname(s))
def say(t): log.write(t + '\n'); log.flush()
def boot():
    global img, new, on, last, buf, lose
    if new:
        for a in range(0, 0x7d00, 64):
            if a not in new: img[a:a + 64] = b'\xff' * 64
        for a, d in new.items():
            if lose and a == 64: lose = 0; continue
            img[a:a + 64] = d
        open(F + '.out', 'wb').write(img); say('written %d' % len(new)); new = {}
    on = 0; last = -1; time.sleep(float(E('BOOT', '1'))); termios.tcflush(m, termios.TCIFLUSH); buf = b''
while True:
    if not select.select([m], [], [], 1)[0]: continue
    try: buf += os.read(m, 4096)
    except OSError: continue
    while buf:
        if on == 0 or buf[:1] == b'P':
            i = buf.find(HI)
            if i < 0:
                if len(buf) > 64: buf = b''
                break
            buf = buf[i + 12:]
            if deaf: deaf -= 1; say('deaf'); continue
            if termios.tcgetattr(s)[4] != termios.B57600: say('wrong speed'); continue
            on = 1; os.write(m, b'\x06')
        elif buf[:1] == b'E' and on: buf = buf[1:]; say('end'); boot()
        elif on == 1 and buf[:1] == b'F': buf = buf[1:]; on = 2; os.write(m, BANDS)
        elif on == 2 and buf[:1] == b'S':
            if len(buf) < 25: break
            assert buf[:25] == GO; buf = buf[25:]; on = 3; os.write(m, b'\x06'); say('hello')
        elif on == 3 and buf[:1] == b'R':
            if len(buf) < 4: break
            a, k = buf[1] << 8 | buf[2], buf[3]; h = buf[:4]; buf = buf[4:]
            if k == 64 and not a % 64 and a < 0xf280: d = bytes(img[a:a + 64]); os.write(m, h + (d if a >= 0xf000 else mix(d)))
            else: say('bad read %x' % a)
        elif on == 3 and buf[:1] == b'W':
            if len(buf) < 68: break
            a = buf[1] << 8 | buf[2]; d = buf[4:68]; buf = buf[68:]
            if a not in OK or buf[3:4] and 0: say('bad write %x' % a); continue
            if a <= last: say('out of order %x' % a)
            last = a
            if cut and len(new) + 1 == cut: cut = 0; new.pop(last, None); say('cut'); boot(); continue
            new[a] = mix(d); os.write(m, b'\x06')
        else: say('unexpected ' + buf[:4].hex() + ' in state %d' % on); buf = b''
