<img src="images/icon.png" width="128" alt="KITSUNE">

# KITSUNE CPS 2.70, and KITSUNE v2.26 for the Radtel RT-4D

Two things, both free and open source:

- **KITSUNE CPS**, a Mac program that edits channels and settings, backs up and installs firmware on the **RT-4D**, the **RT-890**, the
  **RT-752** and the **KSUN UV60D**. It also edits the channels and settings of the **Baofeng UV-13 Pro V2** and **UV-5RX3**, the
  **Radtel RT-900 BT**, the **Wouxun KG-UV9PX+** and **KG-UV980P**, the
  **TIDRADIO TD-M8S**, the **Explorer QRZ-1** and the **Yaesu FT5DR**, which keep their maker's firmware
- **KITSUNE**, firmware for the **RT-4D**

Independent and unofficial: not made or endorsed by Radtel, Baofeng, Wouxun, TIDRADIO, Explorer, GigaParts, TYT, Yaesu, RadioFoundry or REFW.

> **The Mac program and its Update button are in use on a real Mac, with real radios. The firmware runs on one or two real radios of each kind; new versions
> are tried in emulators first, and not everything has been tried on the air yet.** Use at your own risk and make the full backup first.

![KITSUNE on the RT-4D: receiving, a DMR channel, spectrum, weather radio, FM broadcast, menu](images/screens.png)

## Highlights

### KITSUNE CPS, for twelve radios

- **Every setting and every button of the radio**, with the same names, groups and order for the four with our firmware
- The **UV-13 Pro V2** and the **RT-900 BT** too, with their maker's firmware: channels and settings, and the side keys of the RT-900 BT, but not
  their FM stations
- The **KG-UV9PX+** with its maker's firmware: channels and all settings, its 20 FM stations, side keys, scan groups, call list and VFO
- The **KG-UV980P**, a mobile radio for 10 m, 6 m, 2 m and 70 cm, the same way: channels and all settings, 20 FM stations, keys, scan groups and VFO
- The **UV-5RX3** for 2 m, 1.25 m and 70 cm, with its maker's firmware: channels, all settings, DTMF codes, band limits and VFO
- The **TD-M8S** with its maker's firmware: its 22 channels, all settings and its side key
- The **QRZ-1** with its maker's firmware: its 200 channels, settings, 24 FM stations and VFO, and files from RT Systems
- The **FT5DR** through its SD card: channels, banks, home channels, scan limits, APRS, WIRES-X and most settings
- Channels, zones, the zone the radio starts in, 40 FM stations with names, and for DMR the talkgroups and contacts
- **Add channels:** ready-made lists from GMRS to satellites, SHTF 200 for a disaster (all of it or the top 20, also as a PDF to print), and repeaters and services near you from RepeaterBook and RadioReference
- **CSV files** for channels, also from CHIRP, and for FM stations, to take a list from one radio to the others
- **Backups… at the top:** every write saves what was on the radio first, and one click brings it back
- **Full backup and firmware install**, with the steps for the radio you chose. Before it installs, it asks the radio which one it is, and
  stops when it is another one. A firmware file from elsewhere is compared with every version we published
- **Newer firmware for each radio** shows as soon as you choose the radio, with the version it has now, and installs with one button. The program has its own Update button
- **Call Sign Lookup** for hams, from the free callbook HamDB.org
- **FCC rules and Band plan:** what changed for hams and GMRS and when it starts, and where your license lets you transmit
- All DMR users from RadioID.net, packed so that every one fits into the RT-4D
- Everything stays on your Mac

![The Channels page of KITSUNE CPS, with a channel in two zones](images/cps.png)

### KITSUNE for the RT-4D

- **DMR** through repeaters and simplex, with caller names, talkgroups, private and all calls, a digital monitor, and DMR in the VFO
- **Large, clear screens** in a typeface drawn for this panel
- **Spectrum**, a **weather radio** for the seven NOAA channels, and **FM broadcast** with 40 stations with names
- **The same buttons, settings and powers** as every MIKA and KITSUNE radio. The buttons can be changed
- **Hold PTT and switch on** to update. The lamp shows reading, writing and scanning
- The transmitter is switched off in every fault: a crash, a DMR module that stops answering, a task that hangs

## New in CPS 2.70

- **A firmware update shows as soon as you choose the radio.** The menu of radios names it, such as "Radtel RT-752: update to MIKA v2.7", and a line under the pages says which version
  is out and which one your radio has. **Show the update** opens the Firmware page
- **The Firmware page starts with the answer:** "Update available" with what is new and one button that gets the file and installs it, or "Your radio is up to date"
- The program remembers which firmware is on each radio: what it installed, what the radio tells, and what you say. The UV60D tells its version when it is connected, the RT-752 with
  Check radio. The RT-4D and the RT-890 can't tell it, so the program asks once and says where the radio shows it
- **New button Call Sign Lookup** at the top right: name, license, address and grid square of a ham, from the free callbook HamDB.org. Only the call sign is sent.
  GMRS call signs aren't in it, and the program says where to find those
- **Check radio is quicker** when the RT-4D is on the RT-890's page or the other way round, and names the right radio. Before, the RT-4D got no answer there
- The firmware versions were read from the four real firmware files in emulators, and a whole update was tried there. The lookup was tried with a stand-in for HamDB.org. Neither was tried on a real radio or with the real site yet

All versions are in [CHANGELOG.md](CHANGELOG.md), and [source/KITSUNE.md](source/KITSUNE.md) describes the RT-4D firmware.

## Download

| File | For |
|---|---|
| [KITSUNE-CPS-2.70.dmg](downloads/KITSUNE-CPS-2.70.dmg) | The Mac program. Contains the firmware files for four radios |
| [KITSUNE-CPS-2.70-mac.zip](downloads/KITSUNE-CPS-2.70-mac.zip) | The same, if the .dmg won't open |
| [KITSUNE_v2.26_RT-4D.bin](firmware/KITSUNE_v2.26_RT-4D.bin) | The RT-4D firmware alone |

On a file's page, use the download button at the top right. Checksums are in `SHA256SUMS`.
The other radios have their own pages: [KITSUNE-UV-60D](https://github.com/DarthShibas/KITSUNE-UV-60D),
[MIKA-RT-890](https://github.com/DarthShibas/MIKA-RT-890) and [MIKA-RT-752](https://github.com/DarthShibas/MIKA-RT-752).

## Install

### Install the Mac program

1. Open the .dmg and drag **KITSUNE CPS** onto **Applications**.
2. Open it. macOS stops it the first time, because it isn't signed with a paid Apple developer account: choose **Done**,
   open **System Settings > Privacy & Security**, and choose **Open Anyway**.
3. It opens in your usual browser. Everything stays on your Mac.
4. Choose your radio in the menu at the top left.
5. Later versions: use the **Update** button at the top. It brings the program, and macOS doesn't ask again. Checking for updates asks this GitHub page for two small files; nothing about you or your radios is sent.
   Call Sign Lookup sends the call sign you enter to HamDB.org.
   The DMR user list comes from RadioID.net, only when you ask for it.

### Back up and install firmware

Open the **Firmware** tab of your radio:

1. **Back up** the whole radio, once.
2. **Check for newer firmware** gets the newest file for this radio. The radio isn't changed by that.
3. **Check radio**: with the radio switched on normally, the program asks it which one it is. Nothing is written.
4. **Install**, with the steps on the page. Without a check it asks the radio first, and when it is another one, nothing is installed. A radio
   that doesn't start any more can't be asked: for that there is **The radio doesn't start**, and you go by its label. If
   it is in its update mode already, **An update broke off** does the same.

**RT-4D:** if the first start says "Memory in use", another firmware has left data in the area KITSUNE needs. Make the full backup if you haven't
yet, then hold 1 to clear it. EXIT starts without it, and then nothing is saved.

| | RT-4D | RT-890 | RT-752 | UV60D |
|---|---|---|---|---|
| Update mode | Hold PTT while switching on | Hold PTT while switching on | Hold PTT while switching on | Hold PTT while switching on with the cable unplugged, then plug it in |
| The first time, and after an update that broke off | The same | Hold both side keys while switching on | First time: just switch on. Broken off: hold PTT and both side keys while switching on | The same |
| Screen in the update mode | Dark or blank: the maker's loader runs | FIRMWARE UPDATE. After an update that broke off: dark | FIRMWARE UPDATE, then dark while the maker's loader writes | Dark: the maker's loader runs |
| Screen while reading and writing channels | PC LINK | PC LINK | PC LINK | PC LINK |
| Lamp during the update | Up to the maker's loader | Flashes | Up to the maker's loader | On: the maker's loader |
| Reading and writing channels | Switch on normally. KITSUNE v1.5 and older: hold DOWN while switching on | Switch on normally | Switch on normally | Switch on normally |

The UV-13 Pro V2, the UV-5RX3, the RT-900 BT, the KG-UV9PX+, the KG-UV980P, the TD-M8S, the QRZ-1 and the FT5DR aren't in the table: there is no firmware of ours for them, and the program installs none. For
their channels, switch them on normally. The FT5DR goes another way:

**FT5DR:** hold F MENU, touch SD CARD, choose 1 BACKUP and Write to SD. Put the card into the Mac, choose Read SD card, edit, and Write SD card. Back in the
radio, the same menu has Read from SD. If macOS asks whether KITSUNE CPS may use a removable volume, allow it.

PTT is the rule for new versions and new radios too, and so is the lamp: it flashes green while a computer reads, red while it writes, and
during an update wherever our firmware does the update itself.

## Buttons and settings

Every MIKA and KITSUNE firmware comes with the same buttons and settings. This is the rule for new versions and new radios too. The
Buttons page of the CPS changes them. The KG-UV9PX+ keeps its maker's buttons; there the page changes PF1 pressed, PF2 held and PF3 held, and on
the KG-UV980P the keys A, B, C and PF1. The TD-M8S
has one side key: monitor, power, alarm or nothing. The buttons of the UV-5RX3, the QRZ-1 and the FT5DR stay as they are.

| Button | Press | Hold |
|---|---|---|
| Side key 1, upper | Power | Spectrum |
| Side key 2, lower | Weather | Monitor |
| EXIT | Back; on the main screen, switch between A and B | |
| `*` | Scan | Lock the keys, or the key that has the lock printed on it: `#` on the RT-890 and UV60D |
| `#` | Channels or VFO; in FM broadcast, station list or frequency | |
| 0 | Digit | FM broadcast |
| 1 | Digit | Scan |
| 2, 3 | Digit | Switch A/B; channels or VFO |
| 4, 5, 6 | Digit | Copy frequency (RT-4D: channel to VFO); weather; power |
| 7, 8 | Digit | VOX (RT-4D, which can't: FM or DMR in the VFO); reverse |
| 9 | Digit | UV60D call channel, RT-752 last heard, RT-4D call back, RT-890 Night Red |

| Setting | As it comes |
|---|---|
| Transmit time limit, light | 3 minutes, 30 seconds |
| Dual watch, key beep, quiet tail, battery saver | On, where the radio has them |
| Startup beep, key beep, voice prompts | A switch for each. RT-890: all three. RT-752 and UV60D: both beeps, no voice. RT-4D: makes none of them yet |
| Scan | Goes on when the signal ends. The lamp flashes meanwhile; "Scan lamp" switches that off. RT-890: "Standby lamp" for the flash in standby |
| VOX, roger beep, weather alert, automatic key lock | Off |
| FM broadcast | 40 stations with names, 87.5 to 108 MHz. RDS on the RT-752; the FM chips of the other three have none |

## Transmit power

Every MIKA and KITSUNE firmware has the same three, and no others: **Low** 1 W, **Medium** half of High, **High** all
the radio has. This is the rule for new versions and new radios too.

| 2 m / 70 cm | Low | Medium | High |
|---|---|---|---|
| RT-752 | 1 / 1 W | 5.75 / 4.25 W | **11.5 / 8.5 W** |
| RT-890 | **1.1 / 1.1 W** | **2.5 / 1.88 W** | **4.5 / 3.7 W** |
| UV60D | **1.08 / 1.01 W** | 2.4 / 2.1 W | **4.85 / 4.2 W** |
| RT-4D, FM | **0.86 / 1.05 W** | **3.0 / 1.88 W** | **5.8 / 3.6 W** |

Bold: measured on one radio. The others are calculated. Two exceptions: DMR on the RT-4D has only Low and High,
because its DMR module knows only these: 1.65 and 5.4 W, measured on one radio. GMRS channels 8 to 14 always get half a watt at most, narrow (FCC 95.1767).

The FT5DR keeps its maker's four powers. The program uses three of them: Low 1 W (its L2), Medium 2.5 W (L3) and High 5 W, as Yaesu gives them.
The QRZ-1 keeps its maker's powers: 1, 2 and 5 W by its manual.
The UV-5RX3 has High and Low only: 5 W on 2 m, 4 W on 1.25 m and 70 cm, and 1 W, by its manual.
The KG-UV980P keeps its maker's powers. Its Medium is 20 or 10 W, on the Settings page.

The powers of our firmware are fixed, there is nothing to set. Radios of one kind differ, though: a second RT-4D made 2.9 W on 2 m on Low and
0.86 W on 70 cm. With a watt meter and a dummy load you can correct Low there: Menu > Radio Test, hold PTT, Up or Down, and MENU saves it.

## When it transmits

- GMRS channels 8 to 14 always narrow and with half a watt at most. On the RT-4D next to nothing goes out: its
  amplifier starts all at once there, with 1 W or more
- The RT-4D transmits on 136 to 174 and 420 to 480 MHz only
- The program sets channels outside the US amateur bands and GMRS to receive only when it adds them. You can change that for each channel
- Channels with an encryption key are receive only
- The FT5DR transmits on 144 to 148 and 430 to 450 MHz, and can't lock a channel there against transmitting
- The QRZ-1 transmits on 144 to 148 and 420 to 450 MHz as sold. If it was unlocked with the code of its seller, it transmits on 136 to 174 and 400 to 480 MHz.
  The program reads which it is, and never changes it
- What the other radios allow is on their pages. The UV-13 Pro V2, the UV-5RX3, the RT-900 BT, the KG-UV9PX+, the KG-UV980P, the TD-M8S and the QRZ-1 do what their maker's firmware does, so there GMRS 8 to 14 isn't limited to
  half a watt

Transmit only where you are licensed to.

## What it can't do

On the RT-4D:

- No encrypted DMR and no DMR text messages
- DMR has Low and High only: its DMR module knows only these
- No VOX: the microphone doesn't reach the processor. No RDS: the FM chip has none
- DMR was tried through a hotspot, with clear audio, but not through a repeater: there was none to try it on. If you have one, please tell how it went

[source/KITSUNE.md](source/KITSUNE.md) describes how the firmware works, and [source/HISTORY.md](source/HISTORY.md) how it got there.

## Build

- `source/build.sh` fetches RadioFoundry, applies `kitsune-2.26.patch` and builds the firmware. With clang 18 the result is
  the same file as the download, byte for byte.
- `cps/build.sh` makes the .dmg.
- To add a radio to the program, see [cps/radios/README.txt](cps/radios/README.txt).
- `tools/check_page.py` checks that this page belongs to the current version.

## The other radios

| Radio | Firmware |
|---|---|
| Radtel RT-752 | [MIKA-RT-752](https://github.com/DarthShibas/MIKA-RT-752) |
| Radtel RT-890 | [MIKA-RT-890](https://github.com/DarthShibas/MIKA-RT-890) |
| Radtel RT-4D, and the Mac program for all of them | [KITSUNE-RT-4D](https://github.com/DarthShibas/KITSUNE-RT-4D) |
| KSUN UV60D (Quansheng UV-K5) | [KITSUNE-UV-60D](https://github.com/DarthShibas/KITSUNE-UV-60D) |
| Baofeng UV-13 Pro V2 (board UV13S) | None, its maker's firmware stays. Channels and settings in KITSUNE CPS |
| Baofeng UV-5RX3, with 1.25 m | None: it can't be updated. Channels and all settings in KITSUNE CPS |
| Radtel RT-900 BT | None so far, its maker's firmware stays. Channels, settings and side keys in KITSUNE CPS. [MIKA-RT-900-BT](https://github.com/DarthShibas/MIKA-RT-900-BT) |
| Wouxun KG-UV9PX+ | None, its maker's firmware stays. Channels and all settings in KITSUNE CPS |
| Wouxun KG-UV980P, a mobile radio | None, its maker's firmware stays. Channels and all settings in KITSUNE CPS |
| TIDRADIO TD-M8S | None, its maker's firmware stays. Channels, all settings and the side key in KITSUNE CPS |
| Explorer QRZ-1 | None, its maker's firmware stays. Channels, settings, FM stations and VFO in KITSUNE CPS |
| Yaesu FT5DR | None, its maker's firmware stays. Channels, banks, APRS and most settings in KITSUNE CPS, through its SD card |
| MIKA ATS25X1, a receiver | [MIKA-ATS25X1](https://github.com/DarthShibas/MIKA-ATS25X1) |

## License

MIT. The firmware is based on [RadioFoundry](https://github.com/radiofoundry/radiofoundry): `LICENSE`, `AUTHORS` and
`CONTRIBUTORS` are theirs. The RT-4D port and the DMR module's start-up order are KC1WSO's work there. The MIKA firmware and the UV60D's KITSUNE inside the Mac program are under the Apache License 2.0; their license and notices
are in `cps/licenses/`. The places of the ZIP codes are from the U.S. Census Bureau. The weather transmitters are from the National Weather
Service, by way of the table in [watchpost](https://github.com/branden-thompson/watchpost).
