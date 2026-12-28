#!/usr/bin/env python3
"""Makes everything a new version of KITSUNE CPS needs: the .dmg and .zip in downloads/, the files behind the
Update button in update/, and SHA256SUMS. Then commit and push; the button finds it a few minutes later.

Before: put the new version in index.html ("Version x.y"), Info.plist, "Read me first.txt" and README.md, and
write a "## New in CPS x.y" section in README.md: its points are what the Update button shows. The section of the version
before goes to the top of CHANGELOG.md, with the new one above it. Take new pictures and set them in tools/page.json.
New firmware for a radio alone doesn't need a new version: release_firmware.py. Firmware that is new here is put on its list as well,
for this version of the program and later."""
import glob, hashlib, shutil, os, re, subprocess, sys, zipfile
import release_firmware as RF, lists
os.chdir(os.path.dirname(os.path.abspath(__file__)))
lists.copy()
rd = lambda p: open(p, "rb").read()
sha = lambda b: hashlib.sha256(b).hexdigest()
V = re.search(r'id="ver">Version ([\d.]+)<', rd("index.html").decode())[1]
readme = rd("../README.md").decode()
for f, t in (("Info.plist", f"<string>{V}</string>"), ("Read me first.txt", f"CPS {V} "), ("../README.md", f"KITSUNE-CPS-{V}.dmg")):
    if t not in rd(f).decode(): sys.exit(f"{f} doesn't say {V}")
sec = re.search(rf"## New in CPS {re.escape(V)}\n(.*?)(?=\n## |\Z)", readme, re.S)
if not sec: sys.exit(f"README.md has no section New in CPS {V}")
notes = [re.sub(r"[*`]", "", " ".join(x.split())) for x in re.split(r"^- ", sec[1].split("\n\nAll versions are in")[0], flags=re.M)[1:]]
subprocess.run(["perl", "-c", "server.pl"], check=True)
if shutil.which("node"):
    for f in glob.glob("radios/*.js"): subprocess.run(["node", "--check", f], check=True)  # a broken one would be missing from the menu
# the bundle: a line for each file (checksum, size, name), an empty line, then the files one after another
files = ["index.html", "server.pl", "rules.txt", "bands.txt", "channels.txt", "zips.txt", "weather.txt"] + sorted(glob.glob("radios/*") + glob.glob("firmware/*.bin") + ["firmware/published.txt"]) + sorted(glob.glob("licenses/*"))
head, body = [], b""
for f in files:
    n = f.replace("licenses/", ""); d = rd(f)
    assert re.fullmatch(r"(?:(?:radios|firmware)/)?[A-Za-z0-9][A-Za-z0-9 ._-]*", n), n
    head.append(f"{sha(d)} {len(d)} {n}"); body += d
b = "\n".join(head).encode() + b"\n\n" + body
fw = []
for f in sorted(glob.glob("radios/*.js")):
    s = rd(f).decode(); i = re.search(r"addRadio\(\{id:'(\w+)'", s); m = re.search(r"fw:\{name:'([^']+)',\s*file:'([^']+)'", s)
    if i and m:
        assert os.path.exists("firmware/" + m[2]), m[2]
        fw.append(f"fw {i[1]} {m[1]}")
os.makedirs("../update", exist_ok=True)
name = f"KITSUNE-CPS-{V}.bundle"
old = sorted(glob.glob("../update/*.bundle"), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
for p in [p for p in old if os.path.basename(p) != name][:-1]: os.remove(p)  # the one before stays for a while
open("../update/" + name, "wb").write(b)
open("../update/latest.txt", "w").write("\n".join(["KITSUNE-CPS-UPDATE 1", f"version {V}", f"bundle {name} {len(b)} {sha(b)}", *fw, *("note " + n for n in notes)]) + "\n")
subprocess.run(["bash", "build.sh"], check=True)
for p in glob.glob("../downloads/KITSUNE-CPS-*"): os.remove(p)
os.rename("build/KITSUNE-CPS.dmg", f"../downloads/KITSUNE-CPS-{V}.dmg")
with zipfile.ZipFile(f"../downloads/KITSUNE-CPS-{V}-mac.zip", "w", zipfile.ZIP_DEFLATED) as z:
    os.chdir("build/dmg")
    for r, _, fs in sorted(os.walk("KITSUNE CPS.app")):
        for n in sorted(fs):
            p = os.path.join(r, n); i = zipfile.ZipInfo(p, (2026, 1, 1, 0, 0, 0)); i.compress_type = 8
            i.external_attr = (0o100755 if n == "kitsune-cps" else 0o100644) << 16; z.writestr(i, rd(p))
    z.write("Read me first.txt")
    os.chdir("../..")
subprocess.run(["rm", "-rf", "build"])
os.chdir("..")
for f in fw:  # the list of firmware must not be behind the program
    i, n = f[3:].split(" ", 1); L = RF.feed().get(i); short = re.search(rf"id:'{i}',name:'[^']+',short:'([^']+)'", "".join(rd(p).decode() for p in glob.glob("cps/radios/*.js")))[1]
    if not L or RF.num(RF.LINE.fullmatch(L[0])[6]) < RF.num(n): RF.put(i, "cps/firmware/" + RF.radio(i)[1][2], n, V, [x.split(": ", 1)[-1] for x in notes if x.startswith(short)])
RF.sums()
print(f"KITSUNE CPS {V}:", len(files), "files,", len(b), "bytes;", ", ".join(fw)); print("\n".join(notes))
sys.exit(subprocess.run([sys.executable, "tools/check_page.py"]).returncode)  # the front page must belong to this version
