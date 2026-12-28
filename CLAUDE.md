# KITSUNE CPS, and KITSUNE for the Radtel RT-4D: how to work here

- `cps/` is the Mac program for all radios, one file for each in `cps/radios/` (start with its `README.txt`). Tests: `cps/tests/README.txt`
- The RT-4D firmware is `source/kitsune-*.patch` on RadioFoundry; `source/KITSUNE.md` describes it as it is now,
  `source/HISTORY.md` has what each version changed inside, newest first. Build: `source/build.sh`
- Release: `cps/release.py`. It takes the points of "New in CPS" in `README.md` for the Update button and writes `SHA256SUMS`, so those
  points must stand on their own. It runs `tools/check_page.py` at the end
- New firmware for a radio comes **without** a new CPS version: `cps/release_firmware.py` puts it on the list in `update/firmware/`, and the
  Firmware page offers it. A new CPS version only when something in the program changes. If the firmware needs that change, release the
  program first, then the firmware with `--cps`
- `release_firmware.py` writes what is new into the radio's file in `cps/radios/`. The other texts there ("about") say what the firmware is now, without
  a history. What several radios need is in `cps/index.html`, once
- The pages FCC rules, Band plan and the ready-made lists of Add channels come from `rules.txt`, `bands.txt` and `channels.txt` in `update/`, without a new CPS version: change the list there, set its
  `checked` date, run `cps/lists.py` and push. Facts only from the Federal Register, the FCC, the ARRL, the NCVEC, AMSAT, ARISS
  or the agency itself, and open every link before
- SHTF 200 has 200 channels, each from an official table or two others that agree: change `cps/tests/shtf.py` from the source too, never from the list. Its line `dates` says
  when it changed last and when it was last compared; both show in the program and on the PDF. RX of digital-only channels doesn't belong in it.
  The number at the end of a channel is its rank for the short lists, 1 to 200, each once: what people use every day and what counts in the first hours comes first. A new channel gets the rank it
  deserves, and the others move. The first 7 letters of a name must differ. `cps/weather.txt` has the weather transmitters (one row each from the Weather Service's CCL.js)
- Data of RepeaterBook and RadioReference never goes into the repository, and neither does an app key or a token: their terms don't allow it
- `update/firmware/published.txt` has the checksum of every firmware version ever published. `release_firmware.py` adds to it; never remove a line
- After a change in the program run `cps/tests/page.py` and `same.py`. They need no private files
- A new radio needs `who(port)` in its file: it tells whether this radio is on the cable, without changing anything. One that works through its
  memory card needs `card` instead: `ft5d.js`
- **This page is the overview of the family.** The tables for buttons, settings, power and update mode cover all radios

<!-- shared: the text below is the same in every MIKA and KITSUNE repository. Change it in all of them. -->
## The front page is part of every update

An update isn't finished until GitHub shows it. With **every** change that reaches a radio:

1. Raise the version in the source, build, test, and put the new firmware file in place of the old one.
2. `README.md` describes what the current version does, as a whole. Change Highlights, keys, settings, power, limits and install steps
   wherever the update made them different. Nothing outdated stays.
3. `README.md` has one "New in" section, for the current version. The one before moves to the top of `CHANGELOG.md`, which has them all.
4. Take new pictures from the released firmware if a screen has changed. Then set `pictures` in `tools/page.json`.
5. `python3 tools/check_page.py` must say ok.
6. Fetch first, because other chats push here too, and keep their changes. Then push to `main`.
7. If the radio is in KITSUNE CPS, its firmware goes there too: in KITSUNE-RT-4D run `cps/release_firmware.py` with the file and what is new,
   and push. **No new version of the program for that**; only when a page, a setting or a text of the program has to change: `cps/release.py`
   first, then the firmware with `--cps` and that version. The tables on that page are brought up to date.

Order of the page: icon, title with the version, what it is and that it is unofficial, how far it is tested, pictures, **Highlights** with
the best first, **New in**, **Install** (update mode, broken-off update, going back), **Buttons and settings**, **Transmit power**, **When it
transmits**, **What it can't do**, **Build**, **The other radios**, **License**. A receiver leaves out the two about transmitting.

## The same on every radio that transmits

- **Buttons:** upper side key power, held spectrum. Lower side key weather, held monitor. EXIT goes back, and on the main screen
  switches A/B. `*` scans, held it locks the keys, unless the lock is printed on another key. `#` channels or VFO, in FM the list or
  the frequency. Held digits: 0 FM broadcast, 1 scan, 2 A/B, 3 channels or VFO, 4 copy frequency, 5 weather, 6 power, 7 VOX, 8 reverse
- **Power:** Low 1 W, Medium half of High, High all the radio has. No others, on every radio we have and every new one. They are fixed in the
  firmware: nobody has to measure or set anything. GMRS 8 to 14: at most half a watt, narrow; a radio that can't do that reliably stays below
- **FM broadcast:** 40 stations with names, RDS where the chip has it
- **Update mode:** hold PTT and switch on. The maker's own loader is never overwritten
- **Lamp:** green while a computer reads, red while it writes, flashing during an update and while scanning ("Scan lamp", on as standard)
- **Standard settings:** transmit limit 3 minutes, light 30 seconds, dual watch, key beep, quiet tail and battery saver on, scan goes on
  after the signal, VOX, roger beep and weather alert off
- **Sounds:** startup beep, key beep and voice prompts, each with its own switch, in the group Sounds of KITSUNE CPS, in this order. Where a
  radio doesn't make one of them, the line stays and says so
- **Every setting and button is in KITSUNE CPS too**, with the same name
- Where a radio can't do one of these, its page says so

## Working with the owner

- **Don't ask for power measurements** on the radios we have (decided December 27, 2026): RT-4D, RT-890, RT-752, UV60D, UV-13 Pro. The powers
  stay as they are. What wasn't measured stays marked as calculated on the pages. Other tests are fine
- A new radio gets basic tests
- One radio at a time. Don't start on another one, or bring one up, until the owner says so

## Always

- Plain English, for people who use radios. Say honestly what was measured, what was tried on a real radio, and what only in an emulator
- No personal data: made-up channel names and stations, no backups, no call signs, no place names of the owner
- No code or files of the makers. Keep the credits and licenses of others
<!-- end of shared -->
