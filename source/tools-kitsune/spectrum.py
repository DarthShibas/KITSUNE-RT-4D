#!/usr/bin/env python3
"""The spectrum: one scan of the whole band, peaks, level.  spectrum.py EMULATOR FIRMWARE.bin MEMORY.bin [which]
The emulator: gcc -O2 -w -DHZ=144000000ull -o emu4d emu4d.c -lm. The memory: cps/tests/made.py rt4d of KITSUNE CPS"""
import re, subprocess, sys
E, F, S = sys.argv[1:4]; only = sys.argv[4] if len(sys.argv) > 4 else ""; bad = 0
def tuned(o):  # after MARK: every frequency in 10 Hz that was measured, and True where it was played (sound on for more than 20 ms)
    L = []; lo = hi = 0; au = None
    for m in re.finditer(r"BK (38|39|30|47)=(\w+) t=([\d.]+)", o.split("MARK")[-1] + "BK 47=0000 t=99999999"):
        v = int(m[2], 16)
        if m[1] == "38": lo = v
        elif m[1] == "39": hi = v
        elif m[1] == "47":
            if v >> 8 & 15: au = au or (hi << 16 | lo, float(m[3]))
            else:
                if au and float(m[3]) - au[1] > 20: L.append((au[0], True))
                au = None
        elif v & 0x8000: L.append((hi << 16 | lo, False))
    return L
def stops(o):
    L = [f for f, a in tuned(o) if a]; return [f for i, f in enumerate(L) if not i or L[i - 1] != f]
def scans(o, a, b, st):
    w = list(range(a, b + 1, st)); L = [f for f, p in tuned(o)]; return sum(L[i:i + len(w)] == w for i in range(len(L)))
def t(name, script, f):
    global bad
    if only and not re.search(only, name): return
    o = subprocess.run([E, F, S], input="settle 2\nspikes 400\nrun 6000\n" + script + "stat\n", capture_output=True, text=True, timeout=900).stdout
    ok = f(o) and "faults=0" in o and "resets=0" in o and "AIR ON" not in o; bad += not ok
    print("ok  " if ok else "BAD ", name, "" if ok else (stops(o), len(tuned(o)), re.findall(r"faults=\d+ resets=\d+|RESET.*", o)[-1:]), flush=True)
def sig(*a): return "".join("sig %d %d\n" % x for x in a)
A = [15200000, 15400000, 15540000]; S3 = sig(*((f, 170) for f in A)); UP = "key UP 80 1500\n"; DN = "key DOWN 80 1500\n"; M = "bklog 1\necho MARK\n"
def E1(s="", wait=8000): return s + "key F1 900 6000\n" + M + "key 2 80 %d\n" % wait  # 2 m, then EMERGENCY1
one = lambda o: scans(o, 15080000, 15600000, 1250)
if __name__ == "__main__":
    t("opened: once to the end, in spite of a signal", sig((14600000, 170)) + M + "key F1 900 15000\n", lambda o: scans(o, 14400000, 14800000, 1250) == 1 and 14600000 not in stops(o))  # the others are the main screen
    t("another band: the same", E1(S3, 20000), lambda o: one(o) == 1 and stops(o) == [] and tuned(o)[-1][0] == 15600000)
    t("Up: from peak to peak, from the lower end on", E1(S3) + UP * 4, lambda o: one(o) == 1 and stops(o) == A + A[:1])
    t("Down: from the upper end on", E1(S3) + DN * 4, lambda o: stops(o) == A[::-1] + A[-1:])
    t("Up during the scan: to the end first", E1(S3, 900) + "key UP 80 9000\n", lambda o: one(o) == 1 and stops(o) == A[:1])
    t("Up held: the band is scanned again", E1(S3) + UP + "key UP 1100 9000\n" + DN, lambda o: one(o) == 2 and stops(o) == [A[0], A[2]])
    t("Down held: the same", E1(S3) + DN * 2 + "key DOWN 1100 9000\n" + UP, lambda o: one(o) == 2 and stops(o) == [A[2], A[1], A[0]])
    t("a new scan finds what is new", E1(sig((A[0], 170))) + "nosig\n" + sig((A[1], 170)) + "key UP 1100 9000\n" + UP * 2, lambda o: stops(o) == [A[1]])
    t("crackling noise: nothing is played", E1() + UP * 3, lambda o: one(o) == 1 and stops(o) == [])
    t("a signal that is gone: it waits, and plays when it comes back", E1(sig((A[0], 170))) + "nosig\n" + UP + "echo HERE\n" + sig((A[0], 170)) + "run 1500\n", lambda o: stops(o) == [A[0]] and stops(o.split("HERE")[0]) == [])
    t("OK before a peak is chosen: nothing is played", E1(sig((A[0], 140), (A[1], 190))) + "key F2 80 1500\n", lambda o: one(o) == 1 and stops(o) == [])
    t("a weak signal is no peak at first", E1(sig((A[1], 78))) + UP, lambda o: stops(o) == [])
    t("9 lowers the level, down to 0 dB", E1(sig((A[1], 78))) + "key 9 60 100\n" * 12 + UP * 50, lambda o: A[1] in stops(o) and len(set(stops(o))) > 15)
    t("6 raises it: not a peak any more", E1(sig((A[1], 105))) + "key 6 60 100\n" * 12 + UP, lambda o: stops(o) == [])
    t("and 9 brings it back", E1(sig((A[1], 105))) + "key 6 60 100\n" * 12 + "key 9 60 100\n" * 12 + UP, lambda o: stops(o) == [A[1]])
    t("6 stops at 40 dB: a strong one is still a peak", E1(sig((A[1], 170))) + "key 6 60 100\n" * 40 + UP, lambda o: stops(o) == [A[1]])
    t("6 held goes on by itself", E1(sig((A[1], 105))) + "key 6 3000 200\n" + UP, lambda o: stops(o) == [])
    t("OK takes the peak along", E1(S3) + UP + "key F2 80 2500\n", lambda o: stops(o)[0] == A[0] and tuned(o)[-1][0] == A[0])
    t("Exit during the scan", E1(S3, 700) + "key EXIT 80 2000\n", lambda o: one(o) == 0 and not any(f in A for f in stops(o)))
    print("failed:", bad)
