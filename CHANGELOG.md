# Changes: KITSUNE CPS, and KITSUNE for the Radtel RT-4D

Newest first. What the current version does as a whole is on the [front page](README.md).

## CPS 2.71

- **New link Buy me a Coffee** at the top right, for everybody who would like to support this work. It opens the owner's page on buymeacoffee.com in a tab of its own

## CPS 2.70

- **A firmware update shows as soon as you choose the radio.** The menu of radios names it, such as "Radtel RT-752: update to MIKA v2.7", and a line under the pages says which version
  is out and which one your radio has. **Show the update** opens the Firmware page
- **The Firmware page starts with the answer:** "Update available" with what is new and one button that gets the file and installs it, or "Your radio is up to date"
- The program remembers which firmware is on each radio: what it installed, what the radio tells, and what you say. The UV60D tells its version when it is connected, the RT-752 with
  Check radio. The RT-4D and the RT-890 can't tell it, so the program asks once and says where the radio shows it
- **New button Call Sign Lookup** at the top right: name, license, address and grid square of a ham, from the free callbook HamDB.org. Only the call sign is sent.
  GMRS call signs aren't in it, and the program says where to find those
- **Check radio is quicker** when the RT-4D is on the RT-890's page or the other way round, and names the right radio. Before, the RT-4D got no answer there
- The firmware versions were read from the four real firmware files in emulators, and a whole update was tried there. The lookup was tried with a stand-in for HamDB.org. Neither was tried on a real radio or with the real site yet

## CPS 2.69

- **Choose how many channels of SHTF 200 you want:** the top 10, 20, 30, 40, 50, 75, 100, 125 or 150, or all 200. The program takes the most important ones that
  your radio can receive. Made for small radios such as the UV-5RX3 with its 128 channels
- Each of the 200 has a rank: first what you talk on, weather warnings and distress, then what is in use every day all over the country, then what comes alive only in a big disaster.
  Nobody counts how much each frequency is used, so the order is our judgment
- **Your weather channel comes first:** enter your ZIP code, GPS or grid, and the program finds the transmitter of the National Weather Service that should come in best, and names it.
  Compared with the Weather Service's own list, the first choice was right for 94 of 100 counties, and one of the first two for 99
- **The PDF has the short list too:** the top 20 fit on one page
- If all 200 don't fit into the free slots, the most important ones go in, not the first ones
- **Shorter names,** such as NOAA 1 and FIREAT1, so that all 200 differ on radios that show only 7 letters. Adding the list again renames the channels you have
- Tried in the program with all twelve radios, not on a real one

## CPS 2.68

- **RT-752, MIKA v2.7: a channel can be in two zones**, such as Local and SHTF. It is on the Zones page and beside each channel. Before, putting
  a channel in a zone took it out of the other one
- **RT-4D, KITSUNE v2.26: choose the zone the radio starts in**, under Receiving on the Settings page. The RT-752 has the same line
- Both radios start on a channel of the chosen zone after Write radio, also when the channels in it have changed. On the RT-752 the main screen
  shows the zone's name instead of its number
- **RT-4D:** deleting or adding a zone doesn't change which one the radio starts in. If that one is deleted, it is All Channels
- Tried with all 200 channels of SHTF 200, with the real firmware in emulators, not on real radios yet

## CPS 2.67

- **SHTF 200 takes over channels you have already.** The same frequency, shift, mode and tones with another name is one channel: it gets the name
  and the rest from the list, so that the radio matches the PDF, and nothing is in it twice
- Such a channel keeps its slot, zone, scan setting and power. Only GMRS channels get the power of the list. A channel you allowed to transmit may
  still do so if the list has a transmit frequency, and becomes receive only if the list says "listen only"
- **Before it adds anything it shows what changes:** which name becomes which. Undo takes it all back
- Adding SHTF 200 again after the list was updated brings the radio up to date
- Channels with another tone are other channels and stay as they are. The other ready-made lists leave out what is in the radio, as before
- Tried in the program with all twelve radios, not on a real one

## CPS 2.66

- **New ready-made list SHTF 200**, on the page Add channels: 200 channels for a disaster, the most important first. GMRS, MURS and ham to talk;
  weather, Coast Guard, aircraft, rescue, fire, police, ambulances, wildfire crews and federal teams to listen
- **SHTF 200** comes from official lists: the federal field guide NIFOG 2.01, the Coast Guard, the FAA, the FCC, the wildfire center and New York
  State. Where those have no number, two other lists agree. Every channel was typed in twice from the sources and compared
- **Save as PDF** on every ready-made list, and on what you found with a search: a clean page to print, with groups, one line for each channel,
  and the date of the last update at the bottom
- **Every ready-made list says when it was last updated** and last compared with its sources
- Digital and trunked channels aren't in it, because these radios can't hear them. A radio that can't tune some of them gets the rest
- The lists on Add channels can say what each channel is for
- **Emergency services, nationwide** has 21 channels instead of 9: the ones where fire departments, ambulances, police and rescue help each other
- Tried in the program with all twelve radios, not on a real one

## CPS 2.65

- **New page Add channels**, for every radio. Tick what you want in a list, and add it. What isn't for ham radio or GMRS is added as receive only
- **Ready-made lists:** ham calling, GMRS, MURS, the space station ISS, satellites, weather, marine, air, railroads, emergency services and MARS
- **Satellites and the ISS** have five channels each against the frequency shift of a pass, with the tone they need. The lists can change without
  a new version of the program, because satellites come and go
- **RepeaterBook and RadioReference from a file:** the CSV files of both sites go in as they are, also through Import CSV
- **Repeaters near you:** by ZIP code, GPS coordinates or grid square, within the miles you choose, by modulation, band, open or private, and on the
  air or not. ZIP codes are looked up on your Mac
- **RepeaterBook and RadioReference online** are built in, but each site has to approve this program first. RadioReference also needs a Premium
  account. The password isn't kept, and goes only to RadioReference
- The online part was tried with stand-ins for both sites, not with the real ones yet. Nothing of this was tried on a real radio

## CPS 2.64

- **New radio: Baofeng UV-5RX3**, the UV-5R with 1.25 m from Radioddity, with the firmware it came with: its 128 channels, all its settings, both VFOs,
  DTMF codes, CSV files, a backup before every write, and copying from and to the other radios
- **UV-5RX3, 1.25 m:** writing to this radio with CHIRP can damage the band limits, and then 222 to 225 MHz no longer transmits. The Settings page
  shows the limits and puts them back. This program writes that part only when you change it
- **UV-5RX3:** opens and saves CHIRP's .img files. Only what differs is sent to the radio, and everything the program doesn't know stays as it is
- **UV-5RX3, firmware:** it can't be updated. The processor in this family of radios can be programmed only once, in the factory
- Compared with CHIRP, channel by channel and setting by setting, and tried with a simulated UV-5RX3. Not on a real one yet

## CPS 2.63

- **New page FCC rules:** the newest changes for Technician, General, Extra and GMRS in plain words, each with the date it was made and the date it
  starts. What is coming is on top, and what is only proposed is kept apart. The license fee goes to $45 on January 27, 2027
- **New page Band plan:** choose your license and see your part of every ham band as a picture, with the usual places for calling, repeaters and FT8.
  Also the channels of GMRS, FRS and MURS
- **May I transmit on …?** Type a frequency on the Band plan page, and it says who may use it and for what
- Both pages come from lists on GitHub, so they change without a new version of the program. Without internet they show the lists that came with it
- They are summaries, with links to the FCC, the Federal Register and the ARRL. What counts is the text there
- Tried in a browser on a computer, not yet on a Mac

## CPS 2.62

- **New radio: Explorer QRZ-1**, with the firmware it came with: its 200 channels, its settings, CSV files, a backup before every write, and copying
  from and to the other radios
- **QRZ-1:** opens CHIRP's .img files and the .QRZ1 files of RT Systems. In those it takes the channels and settings you edited, and not the older
  copy of the radio that is in the same file
- **QRZ-1, FM broadcast:** its 24 stations, also from and to CSV files. The radio keeps no names for them
- **QRZ-1:** a page for the VFO of each side and band, and one that shows what its buttons do. They are fixed in its maker's firmware
- **QRZ-1:** the area with the transmit limits and the calibration is never written. A radio that was unlocked for MARS and CAP stays unlocked
- **QRZ-1:** a TYT TH-UV88, its relative, is left alone
- Tried with a simulated QRZ-1, files of a real one, and compared with CHIRP. Not on a real one through the cable yet

## CPS 2.61

- **RT-752, MIKA v2.6:** firmware can only be installed with PTT held while switching on. Until now it also worked with the radio switched on normally
- **RT-752:** if the radio is switched on normally, Install says that the radio refuses the update, and what to do. Nothing is changed then
- Reading and writing channels, and the full backup, still work with the RT-752 switched on normally
- Tried with an emulated radio running the real firmware

## CPS 2.60

- **Install another .bin** compares the file with every MIKA and KITSUNE version that was ever published, and says which one it is, unchanged, or that it is
  not one of them. An older version is named as such
- **A file that calls itself MIKA or KITSUNE but isn't the same as any published version** gets a warning: it may be damaged or changed
- This isn't a virus scan. For other firmware, such as the maker's, the program can't tell whether it is safe, and says so
- **A damaged file for one radio** isn't taken for firmware of the RT-4D any more
- It works without internet too, except for versions newer than the program
- Tried in a browser with real, changed and foreign files

## CPS 2.59

- **New radio: Yaesu FT5DR**, with its maker's firmware, by way of its microSD card and without a cable: make a backup on the radio, put the card into the
  Mac, and Read SD card and Write SD card do the rest
- **FT5D:** its 900 channels with C4FM and AMS, 24 banks, home channels, scan limits, skipped frequencies, the VFO of each band, WIRES-X rooms, and more than
  180 settings, APRS among them. The Settings page lists the ones that can only be changed on the radio
- **FT5D:** opens files from RT Systems (.FT5D), CHIRP (.img) and ADMS-14 (.ft5d), and takes channels from the other radios and gives them its own
- **FT5D:** every write keeps a copy of the card's backup first, changes only what the pages show, and reads the file back
- **CSV files** may have wide FM and C4FM channels. Radios that can't do them leave them out and say so
- Tried with a simulated card, a real FT5D's file and against CHIRP, but nothing has been loaded into a real FT5D yet

## CPS 2.58

- **New radio: Wouxun KG-UV980P**, the mobile radio, with the firmware it came with: its 999 channels, all its settings, CSV files, a backup before every
  write, and copying from and to the other radios
- **KG-UV980P, buttons:** the Buttons page changes the keys A, B, C and PF1. FM broadcast, Scan and Power are among the functions of A, B and C
- **KG-UV980P, FM broadcast:** its 20 stations, also from and to CSV files. The radio keeps no names for them
- **KG-UV980P:** pages for its 10 scan groups and the VFO of each band. Repeater, fan, voltage limits and frequency limits are on the Settings page
- **KG-UV980P:** opens and saves CHIRP's .img files. A radio without a 10 m band, such as the KG-1000G, is left alone
- Tried with a simulated KG-UV980P and compared with CHIRP, channel by channel and setting by setting. Not on a real one yet

## CPS 2.57

- **New radio: TIDRADIO TD-M8S**, with the firmware it came with: all 22 channels, all its settings and its side key, CSV files, a backup before
  every write, and copying from and to the other radios
- **TD-M8S:** opens CHIRP's .img files. CHIRP takes this radio for a BF-888, shows 16 of its channels, each under the wrong number, and mistakes part of
  its calibration for settings. Don't change its settings there
- **TD-M8S:** a real BF-888 gives the same answer on the cable. The program looks at the memory before it writes, and leaves a BF-888 alone.
  The calibration is in the backup, but never written
- **UV-13 Pro and RT-900 BT, a mistake corrected:** "Side A shows" on the Settings page wasn't written: the radio kept what it had. If you changed it
  before, read the radio, set it again and write
- The TD-M8S was tried with a simulated radio, a real radio's memory and against its maker's program, not on a real one through the cable yet

## CPS 2.56

- **New radio: Wouxun KG-UV9PX+**, with the firmware it came with: its 999 channels, all its settings, CSV files, a backup before every write, and
  copying from and to the other radios
- **KG-UV9PX+, side keys:** the Buttons page changes PF1 pressed, PF2 held and PF3 held. The other three presses are fixed in its maker's firmware
- **KG-UV9PX+, FM broadcast:** its 20 stations, also from and to CSV files. The radio keeps no names for them
- **KG-UV9PX+:** pages for its 10 scan groups, the DTMF call list and the VFO of each band. The frequency limits are on the Settings page
- **KG-UV9PX+:** opens and saves CHIRP's .img files, and leaves other KG-UV9 radios alone. The calibration is never written
- Tried with a simulated KG-UV9PX+ and against CHIRP, not on a real one yet

## CPS 2.55

- **New radio: Radtel RT-900 BT**, the model with Bluetooth, with the firmware it came with, V1.20P. Its 999 channels, settings and side keys, CSV
  files, a backup before every write, and copying from and to the other radios
- **RT-900 BT:** opens and saves CHIRP's .img files, and backs up the calibration too. The calibration is never written
- **RT-900 BT:** after a write the radio starts again, and only then the program reads everything back to check it
- **RT-752:** no longer takes an RT-900 file for one of its own
- Tried with a simulated RT-900 BT, not on a real one yet

## CPS 2.54

- **Firmware page:** it said that MIKA v2.5 for the RT-752 and KITSUNE v2.21 for the UV60D hadn't been on a real radio yet. Both have
- **These notes keep up by themselves:** the page takes them from the list on GitHub, also when the firmware is still the same version
- Tried in a browser with a copy of that list

## CPS 2.53

- **The whole program was gone through** for mistakes and leftovers. What you see and how you use it stays the same, apart from the points below
- **Firmware page:** it says what is new in this version, and what the firmware is. Before, it listed all old versions, and some of that wasn't
  true any more. The history is in each radio's CHANGELOG
- **RT-752:** a damaged file that holds nothing but zeros is refused. Before, it opened as an empty list
- **Buttons pages:** a screen reader says which button each choice belongs to, on every radio
- **Texts corrected:** where the firmware comes from, how to get a backup back, and the keys of the UV60D's spectrum
- **Smaller:** code that every radio had for itself is there once now, and tests that couldn't run any more are gone
- Tried with emulated radios running the real firmware: read, change, write and read back on the RT-4D, RT-890, RT-752 and UV60D. The UV-13 Pro was simulated

## CPS 2.52

- **RT-752, MIKA v2.5:** "Allow" for each channel, Receive only or Receive and transmit, is in the radio's menu too, number 15
- **RT-752:** a channel outside the US amateur bands and GMRS is receive only until you choose otherwise, also one nobody has chosen for.
  The Channels page shows it that way, and the menu numbers on the Settings page fit
- **Several channels at once:** next to Receive only there is Receive and transmit now, for every radio. AM channels are left out
- Tried with emulated radios

## CPS 2.51

- **Backups… at the top** lists the copies this program made of the radio, the newest first, with the number of channels in each. Open one and
  choose Write radio, and it is back on the radio. No Finder needed: a double click there says that the disk image is damaged, because macOS
  takes .img files for disks
- **Copy from another radio** has the same list, for the backups of the other radios
- **An empty radio after a write that broke off:** Read radio leads straight to that list
- Backups… brought the channels of a real RT-890 back. The rest was tried with emulated radios

Firmware since then, on the Firmware page of the program:

- **RT-4D, KITSUNE v2.25:** the screen keeps A and B while it scans, and dual watch goes on afterwards
- **RT-4D:** Up and Down while scanning go on in that direction instead of stopping the scan
- **RT-4D:** the squelch works on AM. Before, noise in the air band opened it and held the scan
- **RT-4D, KITSUNE v2.24:** three fixed powers with nothing to set: Low 1 W, Medium half of High, High all the radio has. Medium on 70 cm is 1.8 W now instead
  of 2.9 W, not measured yet. GMRS channels 8 to 14 send next to nothing, because the amplifier can't make half a watt reliably
- **RT-4D, KITSUNE v2.23:** more ranges for setting Low on Radio Test: D goes on to its end, E and F are new
- **RT-4D, KITSUNE v2.22:** two more ranges, C and D, for setting Low where the power jumps in the first two

## CPS 2.50

- **RT-890, MIKA v3.11:** the green flash every 5 seconds in standby can be switched off, on the Settings page or in menu 84 of the radio
- **Copy from another radio:** the button is always there now. Without the other radio's channels open, as after a start, it takes them from a
  file or a backup
- **An empty radio after a write that broke off:** when Read radio finds no channels, the program says where the copy from before the write is
- Tried with emulated radios

## CPS 2.49

- **After a broken-off update:** when the radio waits in its update mode, Install now offers "An update broke off" and goes on from there.
  Before, it only said to switch the radio off and on normally, which a radio with half a firmware can't do
- **UV60D:** when an update breaks off, the message says what to choose for the next try
- Tried with an emulated radio in its update mode

Firmware since then, on the Firmware page of the program:

- **RT-4D, KITSUNE v2.21:** finer steps for Low on 70 cm and GMRS, and a second range with EXIT, because one step could jump from 0.11 to 1.58 W.
  What was saved with v2.20 stays
- **RT-4D, KITSUNE v2.20:** Low can be set with a watt meter for each radio, on its Radio Test page: hold PTT, Up or Down, and MENU saves it. Two radios gave
  0.86 and 2.9 W with the same setting
- **RT-4D:** GMRS channels 8 to 14 start with next to nothing until they are set that way, because a second radio gave 2 W there and half a
  watt is allowed
- **RT-4D:** the channel's number is under the A or B, so its name has the whole line

## CPS 2.48

- **RT-890:** Write radio doesn't break off any more with "The radio didn't confirm a block". The program left the radio alone for a moment before
  writing, and the radio lost bytes while it drew the PC LINK screen again. It stays in touch now, also with MIKA v3.9 and older
- **RT-890:** a block without an answer is sent again, up to five times
- **RT-890, MIKA v3.10:** the same repaired in the radio itself
- Tried with MIKA v3.9 and v3.10 in an emulator that loses bytes the same way, not on a real radio yet

Firmware since then, on the Firmware page of the program:

- **RT-4D, KITSUNE v2.19:** when another firmware has left data where KITSUNE stores everything, the start asks whether to clear it: hold 1.
  Before, it said "Memory in use" for a moment and went on dark, with its built-in channels and without saving anything

## CPS 2.47

- **RT-4D, KITSUNE v2.16:** one All Channels zone, always the first, with every channel, up to 1024. Before, there were several with 80
  channels each
- **RT-4D:** a zone of up to 200 channels stays one zone. Before, it was cut into "Name", "Name 2" and so on after every 80 channels
- **RT-4D:** Clean up zones, on the Zones page, takes out empty zones, double entries and entries without a channel
- **RT-4D:** Write radio doesn't add zones named "All channels" any more, and leaves out those it made before. Install KITSUNE v2.16, then write
  once
- The zones were tried in an emulator with 449 channels, and work on a real radio

Firmware since then, on the Firmware page of the program:

- **RT-4D, KITSUNE v2.18:** the weather radio opens on the first channel and stays there. OK or `*` looks for the strongest. The channels are
  called NOAA WX1 to NOAA WX7
- **RT-4D, KITSUNE v2.17:** GMRS channels 8 to 14 transmit with half a watt. Nothing was measured there before; this setting measured 0.45 W on
  one radio

## CPS 2.46

- **RT-752, RT-890 and RT-4D:** the FM radio looks the same as on the UV60D. `#` goes from the frequency to the station list and back, the
  station's number is at the top right, and its name is under the frequency
- **RT-890:** repaired, with all 40 stations saved, going back past the first one could land on a wrong station
- **PC LINK** says "Reading and writing" on all four radios
- **RT-752 and RT-890:** the update mode says FIRMWARE UPDATE instead of UPDATE MODE, and the steps in this program say so too
- With it: KITSUNE v2.12 for the RT-4D, with the transmit repairs of v2.11, MIKA v2.3 for the RT-752, MIKA v3.4 for the RT-890 and KITSUNE v2.14 for the UV60D. The new screens
  were tried in emulators, not on real radios yet

Firmware since then, on the Firmware page of the program:

- **RT-4D, KITSUNE v2.15:** Radio Test can try the power steps on GMRS channels 8 to 14 too, to find their half watt with a watt meter and a
  dummy load. Nothing has been measured there so far. The page shows the step while PTT is held
- **RT-4D, KITSUNE v2.14:** Low on 70 cm is 1 W. It was 1.55 W; the new setting measured 1.08 W on one radio
- **RT-4D:** GMRS channels 8 to 14 are stronger, for a little under half a watt. With v2.13 nothing was measured there. The new setting
  isn't measured yet
- **RT-4D:** Radio Test has finer steps between nothing and 1 W on 70 cm
- **RT-4D, KITSUNE v2.13:** a frequency you type is taken by itself, at once with all eight digits and after 2 seconds with five or
  more. Before, the screen showed it, but PTT still transmitted on the old frequency until MENU or `#` was pressed
- **RT-4D:** GMRS channels 8 to 14 have a new setting for half a watt. With v2.11 nothing was measured there. Not measured yet
- **RT-4D:** Radio Test can try 16 weaker powers on a watt meter: hold PTT there and press Up or Down

## CPS 2.45

- **Sounds** on the Settings page of every radio, with the same three lines: startup beep, key beep and voice prompts. Where a radio
  doesn't make one of these sounds, the line says so
- **RT-752, MIKA v2.2:** the startup beep has its own switch. Before, it went with the key beep
- On the RT-752, RT-890 and UV60D the startup beep is called "Start: tone" in the radio's menu

Firmware since then, on the Firmware page of the program:

- **RT-4D, KITSUNE v2.11:** Low is set for 1 W from more measurements: with v2.10 it was 0.28 W on 2 m and 1.48 W on 70 cm. GMRS channels
  8 to 14 transmit again; with v2.10 nothing went out there
- **RT-4D, KITSUNE v2.10:** no more bright flash when the radio starts, or when a computer reads or writes
- **RT-4D:** Low is set again after a measurement, for about 1 W. On 2 m it was only 0.05 W
- **RT-4D:** FM broadcast shows the station's name in the top bar, and the screen says PC LINK while a computer reads or writes
- **RT-4D, KITSUNE v2.9:** transmits on 2 m. The radio's switch between the 2 m and the 70 cm amplifier was never set
- **RT-4D:** the FM broadcast radio works. Its chip had no power, so the screen said "FM chip: no answer"
- **RT-4D:** Low and Medium on 70 cm are set after a measurement, for about 1 and 2.5 W

## CPS 2.44

- **UV60D:** "Start: tone" on the Settings page switches the beep at the start on and off. It was part of the start picture and hard to find.
  This needs KITSUNE v2.12 on the radio, which is in this version
- The menu numbers on that page are those of v2.12: from 48 on they are one higher
- The firmware for the other radios is the same as in 2.43, or what the Firmware page has got since

## CPS 2.43

- **UV-13 Pro V2:** Read radio stopped on the first real one and said that the radio calls itself something else. The program took the
  list of its bands for its name. It looks for the name in the right place now. Reading and writing
  work on a real radio
- The firmware for the other radios is the same as in 2.42

Firmware since then, 27 December 2026:

- **RT-4D, KITSUNE v2.8:** the FM squelch no longer stays open on empty channels. It uses the radio's own factory squelch table now
- **RT-4D:** Brightness works, and the light dims and goes off after the time in the settings. Before, it was always fully on
- **RT-4D:** the Shiba Inu is the start picture

## CPS 2.42

- **New radio: Baofeng UV-13 Pro V2**, with the firmware it came with. Channels, settings, CSV files, a backup before every write, and
  copying channels from and to the other radios. It opens and saves CHIRP's .img files. There is no KITSUNE firmware for it, so its
  buttons and FM stations can't be changed here. This was tried with a simulated radio only, not on a real one yet
- **RT-752:** no longer takes a UV-13 Pro file for one of its own
- The firmware for the other radios is the same as in 2.41

## CPS 2.41

- **Check radio** on the Firmware page: the program asks the radio on the cable which one it is, and says so. Install does it first, and
  stops when it is another radio
- **Check for newer firmware** on the Firmware page: gets new firmware for that radio alone. From now on firmware comes that way, and this
  program only gets a new version when something in the program changes
- Install another .bin: a file for another radio is named and refused. Before, the RT-4D's page took one for the RT-752
- The firmware for every radio is the same as in 2.40

## CPS 2.40

- **UV60D, KITSUNE v2.7:** a second try at the battery that shows 100% with the cable in, and at switching on with the cable in. Neither
  worked on the real radio with v2.6. This was tried only in an emulator
- **UV60D:** About, menu 34, shows what the battery sensor measures, to find out more if it still doesn't work
- The firmware for the other radios is the same as in 2.39

## CPS 2.39

- **UV60D, KITSUNE v2.6:** a programming cable no longer makes the battery show 100%
- **UV60D:** switched off and on with the cable in, KITSUNE starts anew instead of staying dark. This was tried only in an emulator, so
  keep plugging the cable in last
- The firmware for the other radios is the same as in 2.38

## CPS 2.38

- **UV60D, installing firmware:** the steps say now to pull the plug out of the radio first, switch it on with PTT held, and plug the cable
  in after that. With the cable in first, the radio may not start or reach its update mode
- The program looks for the UV60D in its update mode for a minute instead of 20 seconds
- The firmware for every radio is the same as in 2.37

## CPS 2.37

- **UV60D, KITSUNE v2.5:** the start picture is the Shiba Inu now. Nothing else changed, so your channels and settings stay
- The firmware for the other radios is the same as in 2.36

## CPS 2.36

- All radios: the FM memory page has Export CSV and Import CSV, so one list of FM stations can go into every radio. An import can add to
  the list or replace it, and Undo is on that page now
- The firmware for the radios is the same as in 2.35

## CPS 2.35

- A new icon: a Shiba Inu, at the top of the page and in the browser's tab. The app itself keeps its old icon until you install this
  version once from the .dmg, because the Update button can't change it
- The firmware for the radios is the same as in 2.34

## CPS 2.34

- All radios: hold PTT and switch on for the update mode. New on the RT-890 and RT-752. To install MIKA v3.1 on the RT-890, hold both side
  keys one last time
- All radios: the lamp flashes green while this program reads, red while it writes, and green while the radio scans. "Scan lamp" in the
  radio's menu and on the Settings page switches the last one off
- RT-890: the lamp also flashes during the update. On the other three the maker's loader does the update, and its lamp can't be changed
- RT-752: MIKA reads and writes the memory itself, and its screen says PC LINK
- RT-752: MIKA v2.0. RT-890: MIKA v3.1. UV60D: KITSUNE v2.4. RT-4D: KITSUNE v2.7

## CPS 2.33

- All radios: the same buttons and the same settings, see "Buttons and settings" in the README. The new firmware sets them once at its
  first start, so buttons and settings you had changed go back to the standard. Squelch, channels, zones and FM stations stay
- All radios: 40 FM stations with names, also on the RT-4D, which has the FM memory page now
- The Settings and Buttons pages have the same groups, names and order for every radio. The RT-890 has a Buttons page too
- RT-752: MIKA v1.9. RT-890: MIKA v3.0. UV60D: KITSUNE v2.3. RT-4D: KITSUNE v2.6
- RT-890: the menu has the order and the names of the other radios, so its numbers have changed
- RT-4D: a weather radio for the seven NOAA channels, and the menu has the groups and names of the other radios

## CPS 2.32

- All radios: three powers, Low, Medium and High, and nothing else. Low is 1 W, Medium about half of High, High all the radio has
- RT-752: MIKA v1.8. RT-890: MIKA v2.9. UV60D: KITSUNE v2.2. RT-4D: KITSUNE v2.5. All four have the new powers
- RT-890: Medium is new. The menus and settings for the strength of low power are gone
- UV60D: User and the five finer low powers are gone. Channels that had them are on Low
- RT-4D: Medium is new on FM. DMR has Low and High only, because the DMR module knows only these
- RT-4D and UV60D: GMRS channels 8 to 14 transmit narrow with half a watt at most, as the RT-752 and RT-890 do

## CPS 2.31

- UV60D: KITSUNE v2.1 has the menu of the other radios: the same order, names and plain values, 34 items instead of 83. The rest is
  behind "More settings"
- UV60D: automatic repeater shift, receive lamp and menu time out, as on the RT-752. A frequency stays exactly as it was typed, and
  what the menu changes on a channel is kept
- UV60D: the compander, the DTMF up and down codes, PTT ID and the DTMF decoder are gone. Cross band and sending DTMF codes stay
- UV60D: the Settings page has the new order and numbers

## CPS 2.30

- RT-890: MIKA v2.8. Wide and Narrow work: before, both used the same very narrow filter
- RT-890: low power starts at about 1.1 W on 2 m and 1.4 W on 70 cm, as measured
- RT-890: GMRS channels 8 to 14 transmit narrow with about 0.4 W, as the FCC's rules ask

## CPS 2.29

- RT-752: MIKA v1.7. More power on GMRS channels 8 to 14: about 0.4 W instead of 0.11 W, still within their half watt

## CPS 2.28

- RT-890: MIKA v2.7. Low power can be set for VHF and UHF, in menus 84 and 85 or on the Settings page
- RT-890: 1.25 m is receive only, because the radio puts out just 0.07 W there

## CPS 2.27

- RT-752: MIKA v1.6. GMRS channels 8 to 14 transmit with half a watt and narrow, channels 1 to 7 with mid power at most, as the FCC's rules ask

## CPS 2.26

- UV60D: a **Settings** page with every setting of the radio, the start text included, a **Buttons** page for what
  each button does pressed and held, and a **Zones** page. They need KITSUNE v2.0 on the radio
- UV60D: KITSUNE v2.0 works like the other radios. Each key held down does what is printed on it, the star key scans, EXIT changes
  between channels and VFO, and a scan ends where it is
- UV60D: zones keep the Up and Down keys, the channel list and the scan inside a group of channels. All channels is always there

## CPS 2.25

- All radios: FM radio has the same keys. The star key looks for the next station, `#` changes between the list and tuning, menu saves a station or takes it out (RT-4D: hold it to take one out), Up and Down step, held they look for a station
- RT-890 and UV60D: EXIT ends a scan on the station you hear, or else on the channel it is at, as on the RT-752
- RT-890: MIKA v2.6. The spectrum works like the RT-752's now, with the same keys
- RT-752: MIKA v1.5 with 30 FM stations with names, and an FM RADIO band in the spectrum
- UV60D: KITSUNE v1.3 with 20 FM stations with names, a calmer spectrum and the new end of a scan
- FM memory page for the RT-752 and the UV60D too

## CPS 2.24

- RT-4D: a DMR users tab. It gets the whole user list from RadioID.net, packs it so that every user fits, and writes it to the
  radio. A DMR call then shows call sign, first name, and city with state and country. Needs KITSUNE v2.4 on the radio
- RT-4D: KITSUNE v2.4, which reads that list. It includes the FM transmit repair of v2.3

## CPS 2.23

- RT-752: MIKA v1.4 with VOX: speaking switches the transmitter on. Five levels, and how long it stays on
- RT-752: a recorder. It keeps the calls you receive, up to about 4 minutes 45 seconds, and plays them on the radio

## CPS 2.22

- RT-4D: KITSUNE v2.3 repairs FM transmit. The radio keyed up on 2 m and 70 cm, but the firmware never switched its power
  amplifier on. The receive filter for each band wasn't switched on either
- RT-4D: FM broadcast radio. Hold 0 to open it; # changes between VFO and stored stations, Up/Down step, held they search, the
  menu key stores a station
- RT-4D: the talkgroup no longer sticks when you change the channel during a DMR call
- RT-4D: every channel shows its number, also with two channels on the screen

## CPS 2.21

- RT-752: MIKA v1.3. No more random call letters on the FM page when a station has no RDS or is weak

## CPS 2.20

- RT-752: MIKA v1.2. Themes and other settings are saved at once, so they are kept when the radio is switched off right after a change

## CPS 2.19

- RT-752: MIKA v1.1. When the scan stops on a station, the knob or UP and DOWN go on scanning in that direction, and EXIT ends the scan there
- RT-752: RDS names change as a whole, and the text is complete sooner

## CPS 2.18

- RT-4D: KITSUNE v2.2. Radio Test shows the DMR module's version correctly, stays still in dual standby, and always shows the
  FM power levels and KITSUNE's version

## CPS 2.17

- RT-4D: KITSUNE v2.1 with high and low power on FM, taken from the levels the factory stored in each radio. Before, FM always
  sent at one low level. Not yet measured on a real radio

## CPS 2.16

- RT-752: MIKA v1.0 with a repaired spectrum. It waits until the signal meter has settled, so the picture stands still
- RT-752: the scan shows every channel, not only every fourth one
- RT-752: transmits on 1.25 m (222 to 225 MHz), and receives 33 cm and 23 cm. Channels up to 1300 MHz can be saved
- RT-752, RT-890, UV60D: the 70 cm band of the spectrum is 420 to 480 MHz. MIKA v2.5 and KITSUNE v1.2

## CPS 2.15

- RT-4D: KITSUNE v2.0 with new screens in large, bold letters: four menu rows at a time, both channels at the same size, and the
  one that receives or transmits white on black
- RT-4D: a spectrum in the radio's menu, or on a key of your choice on the Buttons page
- RT-4D: a Radio Test page in the radio's menu that shows which part of the radio answers

## CPS 2.14

- RT-752: MIKA v0.9 with RDS. The FM page shows the station's name, call letters and text. A full battery shows 100 %
- RT-752: zones are chosen from a list, with All channels at the top
- RT-4D: Write radio always adds a zone "All channels" with every channel, next to your own zones

## CPS 2.13

- RT-752: MIKA v0.8 with real FM broadcast. The radio has an FM chip that Radtel's firmware keeps hidden. Hold 0 to listen
- RT-752: ten FM presets on the Settings page

## CPS 2.12

- RT-752: MIKA v0.7. Repairs the battery sign, which also kept the radio from transmitting. One knob click is one step, and nothing flashes during a scan
- RT-752: FM broadcast is out again. The receiver in this radio can't take in such wide signals
- All radios: GMRS counts as allowed, like the ham bands. The GMRS button adds its 30 channels, or lets the ones you have transmit
- UV60D: KITSUNE v1.1 transmits on GMRS from the VFO too

## CPS 2.11

- RT-4D: KITSUNE v1.6. Read radio and Write radio work while the radio is simply switched on, with no key to hold. Up to v1.5,
  keep holding DOWN: without it the cable can make those versions transmit
- RT-4D: a **Buttons** page: what the side keys do, pressed and held, and what holding 0 to 9 does
- RT-4D: Settings also has dual standby, scan mode, scan dwell and busy lock

## CPS 2.10

- RT-752: MIKA v0.6 with 999 channels instead of 512. Your channels are copied into the new list when it first starts
- RT-752: a Zones page. Ten zones with names keep the knob, the channel list and the scan inside a group of channels
- RT-752: vibration when a signal comes, three ways to resume a scan, and automatic repeater shift

## CPS 2.9

- RT-752: MIKA v0.5. The audio works now: earlier versions never switched the radio chip's audio output on
- RT-752: the keys match what is printed on them (hold the star key to lock, # for channels or VFO), and FM broadcast with ten presets

## CPS 2.8

- RT-4D: KITSUNE v1.5. The four-squares key opens the menu on a tap, and the keys, screen and menu are laid out as in the
  radio's own manual. Your settings and channels stay
- RT-4D: a **Settings** page with the settings of the radio's menu, side keys and DMR ID included. It needs KITSUNE v1.5 on the
  radio
- RT-4D files now hold the settings too, which makes them 1 KB longer. **Save without settings** makes one for RT4D Editor

## KITSUNE v1.5

- **The four-squares key is the menu again, on a tap.** Before, it only did something when held
- Keys also work while the screen is dark; the first press used to be lost
- The screen is laid out as in the RT-4D's own manual: the zone, the main channel large, the second line, an info line
- The orange key changes between channel A and B on the main screen; both are shown
- The menu has the original groups: Basic Set, Key Define, Analog Set, Digital Set, Channel Set, Zone Set
- Side key functions survive a write from the computer

| Key | Tap | Hold |
|---|---|---|
| Four squares | Menu, OK | Save the channel's changes |
| Green | OK. On a DMR channel's main screen: who to call | |
| Orange | Exit. On the main screen: channel A / B | Main screen, from anywhere |
| `*` | Channel name, frequency or number | Lock the keys |
| `#` | Quick settings: power, squelch, tone, monitor | VFO / channel |
| Side key 1 | Monitor | |
| Side key 2 | FM / DMR in the VFO | VFO / channel |

Settings and channels of v1.4 are kept.

## CPS 2.7

- After an update, a message says that it worked, what is new, and which radio firmware is new

## CPS 2.6

- RT-752: a Settings page and a Buttons page. You choose what each button does, pressed and held
- RT-752: MIKA v0.4, which the Buttons page needs. Your settings and channels stay

## CPS 2.5

- Open, Save, Read radio and Write radio are on the left now, just above the Channels tab

## CPS 2.4

- **Update button**: gets the newest program and radio firmware from here, checks it, and starts it. macOS doesn't ask again

## CPS 2.3

- **KSUN UV60D** (the same radio as the Quansheng UV-K5): channels, names and scan lists, CHIRP's .img files, a backup of the whole
  memory, and **KITSUNE v1.1**, a new firmware for it. The calibration and the settings are never written

## CPS 2.2

- RT-752: MIKA v0.3. It repairs v0.1 and v0.2, which left the screen dark and the vibration motor on. To install over those two,
  hold PTT and both side keys while switching the radio on

## CPS 2.1

- **Write radio** sends every change, settings included. There is nothing to choose any more
- The version is at the top, beside the name, and in the title of the browser tab
- RT-890: MIKA v2.4; its menu 80 is now called Scan List, and the menu closes by itself after 20 seconds
- RT-752: MIKA v0.2, and one list of 512 channels instead of two sides of 250

## CPS 2.0

- The channel list shows every slot of the radio, empty ones too. Mark several channels with the ticks, Shift or the Command key to
  move, delete or change them together, or drag them to another place. Zones and scan lists follow. **Undo** takes back up to 40 steps
- RT-890: MIKA v2.3, and an **FM memory** page: 30 broadcast stations with names, which `#` shows on the radio

## CPS 1.9

- **Radtel RT-752**: channels of both sides, full backup, and MIKA v0.1, the first test version of a new firmware for it. The full
  backup also brings the old firmware back

## CPS 1.8

- RT-890: every setting of the radio's menu, scan list names, FM stations with names, and MIKA v2.2
- Both radios: a channel added outside the US amateur bands and GMRS is set to receive only. **Allow** changes that for one channel;
  **Others to receive only** does it for the channels that are there already
- One set of twelve color themes for every radio with a color screen: [cps/radios/THEMES.txt](cps/radios/THEMES.txt).
  The RT-4D's screen is black and white

## KITSUNE v1.4

- The transmitter is switched off in every fault: a crash, a DMR module that stops answering, a task that hangs. In v1.3 it
  could stay on the air
- After you transmit, a channel with an RX tone receives correctly again without changing channels
- A caller's name can no longer be garbled while a setting is being saved
- Monitor on the upper side key and in the quick menu; the three side keys can be changed in Settings > Keys
- Mic gain works on FM. Menu entries that did nothing on this radio, and all leftovers of other firmware, are gone

Settings and channels of v1.3 are kept.
