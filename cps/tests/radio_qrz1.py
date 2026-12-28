# An Explorer QRZ-1 on a pseudo terminal, after what CHIRP's TH-UV88 driver expects. radio_qrz1.py memory.img namefile
# NAME: what it calls itself. DEAF=n: doesn't answer the first n times. CUT=n: stops answering at the nth block written, once. BAD=n: every nth block has a wrong byte.
# NOSUM=1: its sums mean something else. SLOW=n: takes n seconds after a write before it answers again. As the real one, it starts with side B after a write
import os, pty, select, sys, time, tty
F, NAME = sys.argv[1:3]; img = bytearray(open(F, 'rb').read()[:0x22a0]); E = lambda k, d='0': os.environ.get(k, d)
who = E('NAME', 'UV78').encode(); deaf, cut, wrong, nosum, slow = (int(E(k)) for k in ('DEAF', 'CUT', 'BAD', 'NOSUM', 'SLOW')); state = None; writes = blocks = 0; until = 0; wrote = False
m, s = pty.openpty(); tty.setraw(s); log = open(F + '.log', 'w'); buf = b''; open(NAME, 'w').write(os.ttyname(s))
H, TO = b'\xfe\xfe\xee\xef', b'\xfe\xfe\xef\xee'; OK = TO + b'\xe6\0\xfd'
def say(t): log.write(t + '\n'); log.flush()
def chk(b): return -sum(b) & 255
while True:
    if not select.select([m], [], [], 1)[0]: continue
    try: buf += os.read(m, 4096)
    except OSError: continue
    if time.time() < until: buf = b''; continue
    while buf:
        i = buf.find(H); buf = buf[i:] if i >= 0 else b''
        if len(buf) < 6: break
        c = buf[4]; n = {0xe0: 10, 0xe2: 10, 0xe3: 10, 0xe5: 10, 0xeb: 12, 0xe4: 45}.get(c)
        if not n: buf = buf[4:]; continue
        if len(buf) < n: break
        p, buf = buf[:n], buf[n:]
        if p[-1] != 0xfd: say('no end'); continue
        if c in (0xe0, 0xe2, 0xe3, 0xe5) and p[5:9] != b'UV78': say('another name'); continue
        if c == 0xe0:
            if deaf: deaf -= 1; say('deaf'); continue
            state = 'hello'; os.write(m, TO + b'\xe1' + who + b'\0' * 26 + b'\xfd'); say('hello')
        elif c in (0xe2, 0xe3):
            if state != 'hello': say('out of turn'); continue
            state = 'read' if c == 0xe2 else 'write'; os.write(m, OK); say(state)
        elif c == 0xe5:
            if wrote: img[0x1143] &= ~4; until = time.time() + slow; wrote = False; open(F + '.out', 'wb').write(img)
            state = None; say('bye')
        else:
            a, k = int.from_bytes(p[5:9], 'big'), int.from_bytes(p[9:11], 'big')
            if c == 0xeb and state == 'read' and k == 32 and a + k <= len(img):
                b = p[5:11] + bytes(img[a:a + k]); q = chk(b); blocks += 1
                if nosum: q = 0x5a
                if wrong and blocks % wrong == 0: b = b[:20] + bytes([b[20] ^ 1]) + b[21:]
                os.write(m, TO + b'\xe4' + b + bytes([q]) + b'\xfd')
            elif c == 0xe4 and state == 'write' and k == 32:
                if chk(p[5:43]) != p[43]: say('wrong sum'); continue
                writes += 1
                if cut and writes == cut: cut = 0; state = None; wrote = True; say('cut'); continue
                img[a:a + 32] = p[11:43]; wrote = True; say('write %x' % a); os.write(m, OK)
            else: say('not in the right mode')
