<img src="images/icon.png" width="128" alt="KITSUNE">

# KITSUNE CPS 2.45, and KITSUNE v2.11 for the Radtel RT-4D

Two things, both free and open source:

- **KITSUNE CPS**, a Mac program that edits channels and settings, backs up and installs firmware on the **RT-4D**, the **RT-890**, the
  **RT-752** and the **KSUN UV60D**. It also edits the channels and settings of the **Baofeng UV-13 Pro V2**, which keeps its maker's
  firmware
- **KITSUNE**, firmware for the **RT-4D**

Independent and unofficial: not made or endorsed by Radtel, Baofeng, RadioFoundry or REFW.

> **The Mac program and its Update button have run on a real Mac. The firmware has been tested mostly in emulators.** Use at your own risk and make the full backup first.

![KITSUNE on the RT-4D: receiving, a DMR channel, spectrum, weather radio, FM broadcast, menu](images/screens.png)

## Highlights

### KITSUNE CPS, for five radios

- **Every setting and every button of the radio**, with the same names, groups and order for the four with our firmware
- The **UV-13 Pro V2** too, with its maker's firmware: channels and settings, not its buttons and FM stations
- Channels, zones, 40 FM stations with names, and for DMR the talkgroups and contacts
- **CSV files** for channels, also from CHIRP, and for FM stations, to take a list from one radio to the others
- **Full backup and firmware install**, with the steps for the radio you chose. Before it installs, it asks the radio which one it is, and
  stops when it is another one
- **Newer firmware for each radio** with one button on its Firmware page, and an Update button for the program itself
- All DMR users from RadioID.net, packed so that every one fits into the RT-4D
- Everything stays on your Mac

![The Buttons page of KITSUNE CPS](images/cps.png)

### KITSUNE for the RT-4D

- **DMR** through repeaters and simplex, with caller names, talkgroups, private and all calls, a digital monitor, and DMR in the VFO
- **Large, clear screens** in a typeface drawn for this panel
- **Spectrum**, a **weather radio** for the seven NOAA channels, and **FM broadcast** with 40 stations with names
- **The same buttons, settings and powers** as every MIKA and KITSUNE radio. The buttons can be changed
- **Hold PTT and switch on** to update. The lamp shows reading, writing and scanning
- The transmitter is switched off in every fault: a crash, a DMR module that stops answering, a task that hangs

## New in CPS 2.45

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

All versions are in [CHANGELOG.md](CHANGELOG.md), and [source/KITSUNE.md](source/KITSUNE.md) has the details of the RT-4D firmware.

## Download

| File | For |
|---|---|
| [KITSUNE-CPS-2.45.dmg](downloads/KITSUNE-CPS-2.45.dmg) | The Mac program. Contains the firmware files for four radios |
| [KITSUNE-CPS-2.45-mac.zip](downloads/KITSUNE-CPS-2.45-mac.zip) | The same, if the .dmg won't open |
| [KITSUNE_v2.11_RT-4D.bin](firmware/KITSUNE_v2.11_RT-4D.bin) | The RT-4D firmware alone |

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
   The DMR user list comes from RadioID.net, only when you ask for it.

### Back up and install firmware

Open the **Firmware** tab of your radio:

1. **Back up** the whole radio, once.
2. **Check for newer firmware** gets the newest file for this radio. The radio isn't changed by that.
3. **Check radio**: with the radio switched on normally, the program asks it which one it is. Nothing is written.
4. **Install**, with the steps on the page. Without a check it asks the radio first, and when it is another one, nothing is installed. A radio
   that doesn't start any more can't be asked: for that there is **The radio doesn't start**, and you go by its label.

| | RT-4D | RT-890 | RT-752 | UV60D |
|---|---|---|---|---|
| Update mode | Hold PTT while switching on | Hold PTT while switching on | Hold PTT while switching on | Hold PTT while switching on with the cable unplugged, then plug it in |
| The first time, and after an update that broke off | The same | Hold both side keys while switching on | First time: just switch on. Broken off: hold PTT and both side keys while switching on | The same |
| Lamp during the update | Up to the maker's loader | Flashes | Up to the maker's loader | On: the maker's loader |
| Reading and writing channels | Switch on normally. KITSUNE v1.5 and older: hold DOWN while switching on | Switch on normally | Switch on normally | Switch on normally |

The UV-13 Pro V2 isn't in the table: there is no firmware of ours for it, and the program installs none. For its channels, switch it on
normally.

PTT is the rule for new versions and new radios too, and so is the lamp: it flashes green while a computer reads, red while it writes, and
during an update wherever our firmware does the update itself.

## Buttons and settings

Every MIKA and KITSUNE firmware comes with the same buttons and settings. This is the rule for new versions and new radios too. The
Buttons page of the CPS changes them.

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
| Scan | Goes on when the signal ends. The lamp flashes meanwhile; "Scan lamp" switches that off |
| VOX, roger beep, weather alert, automatic key lock | Off |
| FM broadcast | 40 stations with names, 87.5 to 108 MHz. RDS on the RT-752; the FM chips of the other three have none |

## Transmit power

Every MIKA and KITSUNE firmware has the same three, and no others: **Low** 1 W, **Medium** about half of High but 2.5 to 4.5 W, **High** all
the radio has. This is the rule for new versions and new radios too.

| 2 m / 70 cm | Low | Medium | High |
|---|---|---|---|
| RT-752 | 1 / 1 W | 4.5 / 4.25 W | **11.5 / 8.5 W** |
| RT-890 | **1.1** / 1 W | **2.5 / 2.8 W** | **4.5 / 3.7 W** |
| UV60D | 1 / 1 W | 2.5 / 2.5 W | 5 / 5 W |
| RT-4D, FM | 1 / 1 W | **3.0 / 2.9 W** | **5.7 / 3.55 W** |

Bold: measured on one radio. The others are calculated and wait for a meter. Two exceptions: DMR on the RT-4D has only Low and High,
because its DMR module knows only these. GMRS channels 8 to 14 always get half a watt at most, narrow (FCC 95.1767).

## When it transmits

- GMRS channels 8 to 14 always narrow and with half a watt at most
- 400 to 420 MHz is receive only: 70 cm is 420 to 480 MHz on every MIKA and KITSUNE radio
- Channels with an encryption key are receive only
- What the other radios allow is on their pages. The UV-13 Pro V2 does what its maker's firmware does, so there GMRS 8 to 14 isn't limited to
  half a watt

Transmit only where you are licensed to.

## What it can't do

On the RT-4D:

- No encrypted DMR and no DMR text messages
- DMR has Low and High only: its DMR module knows only these
- No VOX: the microphone doesn't reach the processor. No RDS: the FM chip has none
- DMR transmit hasn't been tried on the air yet: make the first call on low power to a parrot or somebody nearby

[source/KITSUNE.md](source/KITSUNE.md) lists all changes and limits.

## Build

- `source/build.sh` fetches RadioFoundry, applies `kitsune-2.11.patch` and builds the firmware. With clang 18 the result is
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
| MIKA ATS25X1, a receiver | [MIKA-ATS25X1](https://github.com/DarthShibas/MIKA-ATS25X1) |

## License

MIT. The firmware is based on [RadioFoundry](https://github.com/radiofoundry/radiofoundry): `LICENSE`, `AUTHORS` and
`CONTRIBUTORS` are theirs. The RT-4D port and the DMR module's start-up order are KC1WSO's work there. The MIKA firmware and the UV60D's KITSUNE inside the Mac program are under the Apache License 2.0; their license and notices
are in `cps/licenses/`.
