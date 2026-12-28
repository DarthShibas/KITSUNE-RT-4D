# A KG-UV980P on a pseudo terminal, after what CHIRP's KG-UV980P driver expects: the sum of its first answer is wrong. radio_uv980p.py memory.img namefile
# NAME: what it calls itself. DEAF=n: doesn't answer the first n times. CUT=n: stops answering at the nth block written, once. BAD=n: every nth answer has a wrong sum
import os, pty, select, sys, tty
F, NAME = sys.argv[1:3]; img = bytearray(open(F, 'rb').read()[:0x8000]); E = lambda k, d='0': os.environ.get(k, d)
who = E('NAME', 'KG-UV950R2').encode().ljust(46, b'\0'); deaf, cut, wrong = int(E('DEAF')), int(E('CUT')), int(E('BAD')); on = False; writes = answers = 0
m, s = pty.openpty(); tty.setraw(s); log = open(F + '.log', 'w'); buf = b''; open(NAME, 'w').write(os.ttyname(s))
def say(t): log.write(t + '\n'); log.flush()
def scramble(b):
    k, r = 0x57, bytearray()
    for x in b: k ^= x; r.append(k)
    return bytes(r)
def clear(b): return bytes(x ^ y for x, y in zip(b, b'\x57' + b[:-1]))
def answer(c, d):
    global answers; answers += 1; n = (c + len(d) + sum(d)) & 15
    if answers == 1 or wrong and answers % wrong == 0: n ^= 1
    os.write(m, bytes([0xda, c, 0, len(d)]) + scramble(d + bytes([n])))
while True:
    if not select.select([m], [], [], 1)[0]: continue
    try: buf += os.read(m, 4096)
    except OSError: continue
    while buf:
        i = buf.find(b'\xda'); buf = buf[i:] if i >= 0 else b''
        if len(buf) < 5: break
        c, n = buf[1], buf[3]
        if not 0x80 <= c <= 0x85 or buf[2] != 255: buf = buf[1:]; continue
        if len(buf) < n + 5: break
        d = clear(buf[4:n + 5]); buf = buf[n + 5:]
        if (c + 255 + n + sum(d[:-1])) & 15 != d[-1]: say('wrong sum'); continue
        d = d[:-1]
        if c == 0x80:
            if deaf: deaf -= 1; say('deaf'); continue
            on = True; answer(c, who); say('hello')
        elif c == 0x81: on = False; open(F + '.out', 'wb').write(img); say('bye')
        elif not on: say('not in programming mode')
        elif c == 0x82: a = d[0] << 8 | d[1]; answer(c, d[:2] + bytes(img[a:a + d[2]]))
        elif c == 0x83:
            a = d[0] << 8 | d[1]; writes += 1
            if cut and writes == cut: cut = 0; on = False; say('cut'); continue
            img[a:a + n - 2] = d[2:]; say('write %x %d' % (a, n - 2)); answer(c, d[:2])
