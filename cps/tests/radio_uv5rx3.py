# A UV-5RX3 on a pseudo terminal, after what CHIRP's UV-5R driver and its maker's program do on the cable. radio_uv5rx3.py memory.img namefile
# DEAF=n: doesn't answer the first n times. CUT=n: stops answering at the nth block written, once. FW: another firmware. LONG=1: 12 bytes of answer.
# DROP=1: loses the byte at 0x1fcf when 64 bytes are read there, as newer ones do. LOSE=1: forgets one block. SHORT=n: the connection ends after n blocks, once.
import os, pty, select, sys, termios, tty
F, NAME = sys.argv[1:3]; d = bytearray(open(F, 'rb').read()[:0x1948]); E = lambda k, v='0': os.environ.get(k, v)
mem = bytearray(b'\xff' * 0x2000); mem[:0x1800] = d[8:0x1808]; mem[0x1ec0:0x2000] = d[0x1808:0x1948]; head = bytes(d[:8])
if E('FW', ''): mem[0x1ef0:0x1efe] = E('FW').encode().ljust(14, b'\xff')
if E('LONG') == '1': head = bytes([head[0], 1, 1, head[1], 1, head[2], 1]) + head[3:]
HI = bytes.fromhex('50bbff20120725'); m, s = pty.openpty(); tty.setraw(s); log = open(F + '.log', 'w'); buf = b''; on = 0; n = k = 0; before = False
deaf, cut, lose, short = (int(E(x)) for x in ('DEAF', 'CUT', 'LOSE', 'SHORT')); open(NAME, 'w').write(os.ttyname(s))
def say(t): log.write(t + '\n'); log.flush()
def out(): open(F + '.out', 'wb').write(bytes(d[:8]) + mem[:0x1800] + mem[0x1ec0:])
while True:
    if not select.select([m], [], [], 3)[0]: on = 0; buf = b''; continue  # left alone, it goes back to being a radio
    try: buf += os.read(m, 4096)
    except OSError: continue
    while buf:
        if on == 0 or buf[:1] == HI[:1]:
            i = buf.find(HI)
            if i < 0:
                if len(buf) > 64: buf = b''
                break
            buf = buf[i + 7:]
            if deaf: deaf -= 1; say('deaf'); continue
            if termios.tcgetattr(s)[4] != termios.B9600: say('wrong speed'); continue
            on = 1; before = False; os.write(m, b'\x06')
        elif on == 1 and buf[:1] == b'\x02': buf = buf[1:]; on = 2; os.write(m, head)
        elif on in (2, 4) and buf[:1] == b'\x06': buf = buf[1:]; on = 3; os.write(m, b'\x06')
        elif on == 3 and buf[:1] == b'S':
            if len(buf) < 4: break
            a, q = buf[1] << 8 | buf[2], buf[3]; h = buf[1:4]; buf = buf[4:]; k += 1
            if short and k == short: short = 0; on = 0; say('gone'); continue
            if a + q > 0x2000 or q not in (16, 64) or a % q: say('bad read %x %x' % (a, q)); continue
            r = bytearray(mem[a:a + q])
            if a >= 0x1ec0 and not before: say('upper block read first'); r = bytearray(b'\x55' * q)
            if a < 0x1ec0: before = True
            if E('DROP') == '1' and a == 0x1fc0 and q == 64: r = r[:15] + b'\xff' + r[16:63] + b'\x80'
            os.write(m, b'X' + h + r); on = 4
        elif on == 3 and buf[:1] == b'X':
            if len(buf) < 20: break
            a = buf[1] << 8 | buf[2]; q = buf[3]; x = buf[4:20]; buf = buf[20:]; n += 1
            if q != 16 or a % 16 or not (a < 0x1800 and a not in (0xcf0, 0xdf0) or a in (0x1ee0, 0x1fc0)): say('bad write %x' % a); continue
            if cut and n == cut: cut = 0; say('cut'); on = 0; continue
            if lose and n == 2: lose = 0
            else: mem[a:a + 16] = x
            say('wrote %x' % a); os.write(m, b'\x06'); out()
        else: say('unexpected ' + buf[:4].hex() + ' in state %d' % on); buf = b''
