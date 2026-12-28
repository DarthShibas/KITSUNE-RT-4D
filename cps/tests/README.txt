How the program is tested. Nobody's data is needed: the memories are made up, and the firmware is the released one. The radios are
emulators that run the real firmware. Results that need a real radio are in CHANGELOG.md.

Emulators, all built with  gcc -O2 -o NAME FILE.c -lm
  emu4d    ../../source/tools-kitsune/emu4d.c     emu752   MIKA-RT-752, source/emulator
  emu890   MIKA-RT-890, source/toolchain          emuk5    KITSUNE-UV-60D, emulator
Memories: made.py for the RT-4D, RT-890, RT-900 BT, UV-13 Pro, UV-5RX3, KG-UV9PX+, KG-UV980P, TD-M8S, QRZ-1 and FT5D, fixture.py in MIKA-RT-752 (source/tools), uv60d_keys.py for the UV60D. Start the
firmware once with a new memory and save it before same.py. How each test is started is in its first lines.

The program alone, no radio:
  page.py          every page of every radio; mark, drag, move, delete, undo; files and CSV give back what was saved
  sounds.py        startup beep, key beep and voice prompts on every Settings page
  fmcsv.py         FM stations as CSV from every radio into every other one
  power.py         Low, Medium and High: written, copied to the others, through a CSV
  gmrs.py          the GMRS channels, and receive only outside the ham bands
  allow.py         RT-752: receive only or not for each channel, and the menu numbers
  allzone.py       RT-4D: Write radio leaves the old "All channels" zones out
  shared_byte.py   settings that share a byte are all written: UV-13 Pro, UV-5RX3, RT-900 BT, TD-M8S, QRZ-1
  update.py        the Update button, with good and damaged updates
  adding.py        the page Add channels: every list into every radio, short lists of SHTF 200, weather by place, files, and stand-ins for RepeaterBook and RadioReference
  callsign.py      Call Sign Lookup, with a stand-in for HamDB.org
  shtf.py          SHTF 200 against its sources, typed in a second time, its ranks and names
  lists.py         the pages FCC rules and Band plan: their lists, dates, every license against the table of the FCC
  fwfeed.py        firmware without a new version of the program, and an install with the check before it
With a radio:
  same.py          what every radio must have the same: buttons, 40 FM stations, names of the settings; then changes there and back
  radiocheck.py    Check radio: every radio against every radio's page. Nothing may be written
  zones.py         RT-4D and RT-752: the zone the radio starts in, two zones for a channel, and all of SHTF 200, against the firmware
  set752.py        RT-752: every setting, button, station and zone against MIKA
  cable752.py      RT-752 with Radtel's two channel lists (loader752.py is the radio)
  ptt.py           the update mode with PTT on the RT-890 and RT-752, through the Install button (mcu752.py makes the program memory). RT-752: "normal" is without PTT
  fm.py            the FM memory page
  e4d.py           RT-4D: settings and a channel. users4d.py: the DMR user list, from users_made.py
  uv60d.py         UV60D: files and cable (radio_uv60d.py). uv60d_fw.py: its update mode (loader_uv60d.py)
  uv60d_kitsune.py UV60D: Zones, Settings and Buttons against KITSUNE
  uv13pro.py       UV-13 Pro (radio_uv13pro.py), with faults
  uv5rx3.py        UV-5RX3 (radio_uv5rx3.py), every setting, with faults, and damaged band limits
  rt900bt.py       RT-900 BT (radio_rt900bt.py), with faults
  ft5d.py          FT5D: files, every setting, banks, and a simulated SD card, with faults
  uv9px.py         KG-UV9PX+ (radio_uv9px.py), every setting, with faults
  uv980p.py        KG-UV980P (radio_uv980p.py), every setting, with faults
  tdm8s.py         TD-M8S (radio_tdm8s.py), with faults, and a BF-888 that has to be refused
  qrz1.py          QRZ-1 (radio_qrz1.py), every setting, files of RT Systems, with faults, and against CHIRP's own driver
