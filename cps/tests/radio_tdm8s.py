# A TD-M8S on a pseudo terminal, after what its maker's program and CHIRP's BF-888 driver do on the cable. radio_tdm8s.py memory.img namefile
# DEAF=n: doesn't answer the first n times. CUT=n: stops answering at the nth block written, once. ID: another answer. BOOT: seconds it is away after E.
# LOSE=1: forgets one block. SLOW=1: a pause within its answer, as some BF-888 make. EAT=1: a write changes a byte of the calibration
import os, pty, select, sys, termios, time, tty
F, NAME = sys.argv[1:3]; img = bytearray(open(F, 'rb').read()[:0x3e0]); E = lambda k, d='0': os.environ.get(k, d); ID = bytes.fromhex(E('ID', '5033313037f70000'))
OK = {*range(0, 0x160, 8), 0x2b0, 0x2b8, 0x2c0}; m, s = pty.openpty(); tty.setraw(s); log = open(F + '.log', 'w'); buf = b''; on = 0; n = 0; last = -1
deaf, cut, lose = (int(E(k)) for k in ('DEAF', 'CUT', 'LOSE')); open(NAME, 'w').write(os.ttyname(s))
def say(t): log.write(t + '\n'); log.flush()
def end():
    global on, n, last, buf
    if n: open(F + '.out', 'wb').write(img); say('written %d' % n); time.sleep(float(E('BOOT', '.3'))); termios.tcflush(m, termios.TCIFLUSH); buf = b''
    on = 0; n = 0; last = -1
while True:
    if not select.select([m], [], [], 1)[0]: continue
    try: buf += os.read(m, 4096)
    except OSError: continue
    while buf:
        if on == 0:
            i = buf.find(b'\x02PROGRAM')
            if i < 0:
                buf = buf[-7:]; break
            buf = buf[i + 8:]
            if deaf: deaf -= 1; say('deaf'); continue
            if termios.tcgetattr(s)[4] != termios.B9600: say('wrong speed'); continue
            on = 1; os.write(m, b'\x06')
        elif buf[:1] == b'E': buf = buf[1:]; end()
        elif on == 1 and buf[:1] == b'\x02':
            buf = buf[1:]; on = 2
            if E('SLOW') == '1': os.write(m, ID[:5]); time.sleep(.33); os.write(m, ID[5:])
            else: os.write(m, ID)
        elif on in (2, 4) and buf[:1] == b'\x06': buf = buf[1:]; on = 3; os.write(m, b'\x06')
        elif on == 3 and buf[:1] == b'R':
            if len(buf) < 4: break
            a, k = buf[1] << 8 | buf[2], buf[3]; h = buf[1:4]; buf = buf[4:]
            if k == 8 and not a % 8 and a < 0x3e0: os.write(m, b'W' + h + img[a:a + 8]); on = 4
            else: say('bad read %x' % a)
        elif on == 3 and buf[:1] == b'W':
            if len(buf) < 12: break
            a = buf[1] << 8 | buf[2]; d = buf[4:12]; buf = buf[12:]
            if a not in OK: say('bad write %x' % a); continue
            if a <= last: say('out of order %x' % a)
            last = a; n += 1
            if cut and n == cut: cut = 0; say('cut'); on = 0; n = 0; last = -1; continue
            if lose and a == 8: lose = 0
            else: img[a:a + 8] = d
            if E('EAT') == '1': img[0x3c1] = 0x7f
            os.write(m, b'\x06')
        else: say('unexpected ' + buf[:4].hex() + ' in state %d' % on); buf = b''
