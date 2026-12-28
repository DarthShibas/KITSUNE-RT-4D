#!/usr/bin/env python3
"""New firmware for one radio, without a new version of KITSUNE CPS. The Firmware page offers it a few minutes after the push.

  release_firmware.py rt890 ../MIKA-RT-890/firmware/MIKA_v3.2_RT-890.bin "First point of what is new" "Second point" ...
  release_firmware.py --cps 2.41 rt890 ...    when it needs that version of the program, because a page or a setting here had to change

The version comes from the file's name. The file goes to update/firmware/, where the program finds it, and into the source of the
program (cps/firmware/ and the radio's file in cps/radios/, with what is new), so the next version of the program has it too. The other
texts there ("about", "warn", "done", help) say what the firmware is now, without a history: that is in the firmware's CHANGELOG.md.
Correct them by hand if they aren't right any more. Then commit and push. Only when the program itself changes: release.py."""
import glob, hashlib, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); D = ROOT + "/update/firmware"
rd = lambda p: open(p, "rb").read()
sha = lambda b: hashlib.sha256(b).hexdigest()
num = lambda v: [int(x) for x in re.findall(r"\d+", v)]
LINE = re.compile(r"fw (\w+) (\S+) (\d+) (\S+) (\S+) (.+)")
def version(): return re.search(r'id="ver">Version ([\d.]+)<', rd(HERE + "/index.html").decode())[1]
def radio(i): return next((f, m) for f in glob.glob(HERE + "/radios/*.js") if (m := re.search(r"fw:\{name:'([^']+)',\s*file:'([^']+)'", s := rd(f).decode())) and f"addRadio({{id:'{i}'" in s)
def feed():
    L = {}
    for l in (rd(D + "/latest.txt").decode().splitlines() if os.path.exists(D + "/latest.txt") else []):
        if m := LINE.fullmatch(l): L[m[1]] = [l]
        elif m := re.match(r"note (\w+) ", l): L[m[1]].append(l)
    return L
def put(i, src, name, cps, notes):
    """The file and its lines. The file before stays for a while: GitHub shows the old list for some minutes."""
    os.makedirs(D, exist_ok=True); L = feed(); f = os.path.basename(src); b = rd(src); was = LINE.fullmatch(L[i][0]) if i in L else None
    if was and num(was[6]) > num(name): sys.exit(f"{was[6]} is out already, that is newer than {name}")
    if was and was[6] == name and was[4] != sha(b): sys.exit(f"{name} is out already, with another content. Give the new one a new version")
    if os.path.abspath(src) != f"{D}/{f}": shutil.copyfile(src, f"{D}/{f}")
    L[i] = [f"fw {i} {f} {len(b)} {sha(b)} {cps} {name}"] + [f"note {i} " + " ".join(re.sub(r"[*`]", "", n).split()) for n in notes]
    tail = "_" + f.split("_")[-1]; keep = {f, was[2] if was else f}
    for p in glob.glob(D + "/*" + tail):
        if os.path.basename(p) not in keep: os.remove(p)
    P = D + "/published.txt"; t = rd(P).decode(); l = f"{sha(b)} {f}\n"  # every version ever, so that the program knows its own files. Lines are only added
    if l not in t: t += l; open(P, "w").write(t)
    open(HERE + "/firmware/published.txt", "w").write(t)
    open(D + "/latest.txt", "w").write("KITSUNE-FIRMWARE 1\n" + "".join("\n".join(L[k]) + "\n" for k in sorted(L)))
def sums():
    os.chdir(ROOT); S = sorted(glob.glob("downloads/*") + glob.glob("firmware/*.bin") + glob.glob("cps/firmware/*.bin") + glob.glob("update/*.bundle") + glob.glob("update/firmware/*.bin"))
    open("SHA256SUMS", "w").write("".join(f"{sha(rd(p))}  {p}\n" for p in S))
if __name__ == "__main__":
    a = sys.argv[1:]; cps = None
    if a[:1] == ["--cps"]: cps = a[1]; a = a[2:]
    if len(a) < 3: sys.exit(__doc__)
    i, src, notes = a[0], os.path.abspath(a[1]), a[2:]; f = os.path.basename(src); m = re.fullmatch(r"([A-Z]+)_(v[\d.]+)_([\w-]+)\.bin", f) or sys.exit("The file's name should be like MIKA_v3.2_RT-890.bin")
    js, now = radio(i); name = f"{m[1]} {m[2]}"; was = LINE.fullmatch(feed()[i][0]) if i in feed() else None
    if now[2].split("_")[-1] != f.split("_")[-1]: sys.exit(f"{f} isn't for this radio: its file is {now[2]}")
    cps = cps or (was[5] if was else version())
    if num(cps) > num(version()): sys.exit(f"The program is at {version()}. Release {cps} with release.py first")
    put(i, src, name, cps, notes)
    if now[2] != f: os.remove(f"{HERE}/firmware/{now[2]}")
    shutil.copyfile(src, f"{HERE}/firmware/{f}"); s = rd(js).decode()
    k = s.index("news:[", s.index(now[0])) + 5; _, end = json.JSONDecoder().raw_decode(s, k); s = s[:k] + json.dumps([l.split(" ", 2)[2] for l in feed()[i][1:]], ensure_ascii=False) + s[end:]
    open(js, "w").write(s.replace(now[0], now[0].replace(now[1], name).replace(now[2], f)))
    sums(); print(rd(D + "/latest.txt").decode()); print("Now: texts in", os.path.relpath(js, ROOT) + ", README.md, commit, push")
