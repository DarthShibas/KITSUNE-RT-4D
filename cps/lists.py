#!/usr/bin/env python3
"""The lists behind the pages FCC rules, Band plan and Add channels: rules.txt, bands.txt and channels.txt in update/. The program gets them from GitHub,
so a change needs no new version of the program.

  lists.py    checks them and copies them to cps/, which the next version of the program has in it. Then commit and push

checked DATE: when somebody last compared the list with the sources. Set it every time, also when nothing is new.
WHO: T, G, E for the ham classes, M for GMRS, N for no license.

rules.txt
  item rule|exam|idea WORD MADE STARTS WHO     idea: only proposed. WORD: Decided, Released, Published or Asked, says what MADE is
                                               STARTS: a date, or none. The page sorts by date and says what is coming and what counts
  title, text, do, link NAME|ADDRESS           text and link can be there more than once. do: what it means for the reader
bands.txt (MHz)
  band shortwave|vhf LOW HIGH NAME, then
  use TEXT                                     what the band is good for
  seg WHO LOW HIGH cw|data|voice|all           what the FCC allows (97.301, 97.305). data: and Morse. voice: and Morse
  power WHO TEXT                               only where it isn't 1500 watts
  spot KIND PLACE TEXT                         a habit, not a rule. listen: don't transmit. dial: what the radio shows, the signal is 1.5 kHz higher
  also TEXT
  chan WHO NUMBERS|PLACES|POWER|TEXT           channels, for GMRS, FRS and MURS
  about WHO TEXT, link NAME|ADDRESS            at the end of the page
channels.txt (MHz)
  set both|listen TITLE, text, link            listen: receive only. both: the program still makes it receive only outside the ham bands and GMRS
  dates CHANGED CHECKED                         right after set: when this list changed last, and when it was last compared with its sources
  part TITLE                                   a heading for the channels after it, in the PDF and as a filter
  ch RECEIVE TRANSMIT FM|NFM|AM|USB TONE|- NAME    TRANSMIT 0.0000: receive only. A name has 12 letters at most, and the first 7 have to tell them apart, which is all some radios show. |TEXT after it: what it is for.
                                               |NUMBER after that: how important it is, 1 first, each number once. If one channel of a list has it, all
                                               need it. The page then offers a short list, with the best this radio can hear. The weather channels swap
                                               their numbers among themselves, by who is near. The list GMRS isn't here: the program has it
What counts comes from the Federal Register, the FCC, the ARRL or the NCVEC, with a link to it. Plain words, no opinion on what the FCC should do."""
import datetime, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE) + "/update/"
D = r"\d{4}-\d\d-\d\d"; F = r"\d+(?:\.\d+)?"; LINK = r"link [^|]{2,80}\|https://(?:[\w-]+\.)*(?:gov|army\.mil|amsat\.org|ariss\.org|arrl\.org|ncvec\.org)/[^\s|<>\"]*"
LINE = {"rules": [rf"item (rule|exam|idea) (Decided|Released|Published|Asked) ({D}) ({D}|none) (?=\w)T?G?E?M?", r"title .{5,90}", r"text .{5,400}", r"do .{5,300}", LINK],
    "bands": [rf"band (shortwave|vhf) {F} {F} [\w. ]{{3,20}}", r"(use|also) .{5,200}", rf"seg (?=[TGE])T?G?E? {F} {F} (cw|data|voice|all)", r"power (?=[TGE])T?G?E? .{3,150}",
        rf"spot (cw|data|voice|all|listen|dial) {F}(-{F})? .{{2,80}}", rf"chan [MN] [\w ]{{3,30}}\|{F}( {F})*\|[^|]{{3,30}}\|[^|]{{5,150}}", r"about (?=\w)T?G?E?M?N? .{5,300}", LINK],
    "channels": [r"set (both|listen) .{3,40}", r"part .{3,50}", rf"dates {D} {D}", r"text .{5,300}", LINK, r"ch \d+\.\d{4} \d+\.\d{4} (N?FM|AM|USB) (-|\d+\.\d) [\w ./-]{2,12}(\|[^|]{3,70}(\|\d{1,3})?)?"]}
def check(name, t):
    L = t.split("\n"); bad = []
    if L[0] != f"KITSUNE-{name.upper()} 1" or not re.fullmatch("checked " + D, L[1]) or L[-1] != "": bad.append("the first two lines, or the end of the last one")
    band = None
    for i, l in enumerate(L[2:-1], 3):
        if not any(re.fullmatch(p, l) for p in LINE[name]): bad.append(f"line {i}: {l[:70]}"); continue
        w = l.split(" ")
        if w[0] == "item":
            made, starts = w[3], w[4]
            for d in (made, starts): d == "none" or datetime.date.fromisoformat(d)
            if starts < made: bad.append(f"line {i}: starts before it was made")
        if w[0] == "band": band = (float(w[2]), float(w[3]))
        if w[0] in ("seg", "spot"):
            r = [float(x) for x in (w[2:4] if w[0] == "seg" else w[2].split("-"))]
            if not band[0] <= r[0] <= r[-1] <= band[1] or w[0] == "seg" and r[0] == r[1]: bad.append(f"line {i}: not inside the band")
    if name == "channels":
        for b in t.split("\nset ")[1:]:
            d = b.split("\n")[1].split(" ")
            if d[0] != "dates" or not d[1] <= d[2] <= L[1].split(" ")[1]: bad.append("the dates of: " + b.split("\n")[0])
            else: [datetime.date.fromisoformat(x) for x in d[1:]]
            n = [l.split(" ", 5)[5].split("|")[0][:7].rstrip() for l in b.split("\n") if l.startswith("ch ")]
            if not n or len(set(n)) < len(n): bad.append("the same name twice, or none: " + b.split("\n")[0])
            r = [int(l.split("|")[2]) for l in b.split("\n") if l.startswith("ch ") and l.count("|") == 2]
            if r and sorted(r) != list(range(1, len(n) + 1)): bad.append(f"the ranks aren't 1 to {len(n)}, each once: " + b.split("\n")[0])
    if name == "rules":
        for b in t.split("\nitem ")[1:]:
            k = [x.split(" ")[0] for x in b.strip().split("\n")[1:]]
            if k[:2] != ["title", "text"] or "link" not in k: bad.append("not complete: " + b.split("\n")[1])
    return bad
def copy():
    for n in LINE:
        bad = check(n, open(UP + n + ".txt", encoding="utf-8").read())
        if bad: sys.exit(f"update/{n}.txt:\n  " + "\n  ".join(bad))
    for n in LINE: shutil.copyfile(UP + n + ".txt", f"{HERE}/{n}.txt")
if __name__ == "__main__": copy(); print("ok  ", *(f"{n}.txt" for n in LINE))
