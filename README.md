<img src="images/icon.png" width="128" alt="KITSUNE">

# KITSUNE

Two things:

- **KITSUNE v2.7**, firmware for the Radtel **RT-4D**
- **KITSUNE CPS 2.34**, a macOS program that edits channels, backs up and installs firmware on the **RT-4D**, the **RT-890**, the **RT-752** and the **KSUN UV60D**

Independent and unofficial: not made or endorsed by Radtel, RadioFoundry or REFW.

> **The Mac program and its Update button have run on a real Mac. The firmware has been tested mostly in emulators.** Use at your own risk and make the full backup first.

![KITSUNE v2.0 on the RT-4D](source/screens-2.0.png)

## Download

| File | For |
|---|---|
| [KITSUNE-CPS-2.34.dmg](downloads/KITSUNE-CPS-2.34.dmg) | The Mac program. Contains the firmware files for all four radios |
| [KITSUNE-CPS-2.34-mac.zip](downloads/KITSUNE-CPS-2.34-mac.zip) | The same, if the .dmg won't open |
| [KITSUNE_v2.7_RT-4D.bin](firmware/KITSUNE_v2.7_RT-4D.bin) | The RT-4D firmware alone |

On a file's page, use the download button at the top right. Checksums are in `SHA256SUMS`.
The other radios have their own pages: [KITSUNE-UV-60D](https://github.com/DarthShibas/KITSUNE-UV-60D),
[MIKA-RT-890](https://github.com/DarthShibas/MIKA-RT-890) and [MIKA-RT-752](https://github.com/DarthShibas/MIKA-RT-752).

## Install the Mac program

1. Open the .dmg and drag **KITSUNE CPS** onto **Applications**.
2. Open it. macOS stops it the first time, because it isn't signed with a paid Apple developer account: choose **Done**,
   open **System Settings > Privacy & Security**, and choose **Open Anyway**.
3. It opens in your usual browser. Everything stays on your Mac.
4. Choose your radio in the menu at the top left.
5. Later versions: use the **Update** button at the top. It brings the program and the firmware for every radio, and macOS
   doesn't ask again. Checking for updates asks this GitHub page for one small file; nothing about you or your radios is sent.
   The DMR user list comes from RadioID.net, only when you ask for it.

## Back up and install firmware

Open the **Firmware** tab. It has a full backup, the install button and the steps for the radio you chose.

| | RT-4D | RT-890 | RT-752 | UV60D |
|---|---|---|---|---|
| Update mode | Hold PTT while switching on | Hold PTT while switching on | Hold PTT while switching on | Hold PTT while switching on |
| The first time, and after an update that broke off | The same | Hold both side keys while switching on | First time: just switch on. Broken off: hold PTT and both side keys while switching on | The same |
| Lamp during the update | Up to the maker's loader | Flashes | Up to the maker's loader | On: the maker's loader |
| Reading and writing channels | Switch on normally. KITSUNE v1.5 and older: hold DOWN while switching on | Switch on normally | Switch on normally | Switch on normally |

PTT is the rule for new versions and new radios too, and so is the lamp: it flashes green while a computer reads, red while it writes, and
during an update wherever our firmware does the update itself.

## Channels

Every radio has one list of channels, and A and B both use all of it.

| RT-4D | RT-890 | RT-752 | UV60D |
|---|---|---|---|
| 1,024 | 999 | 999. Radtel's firmware has separate lists for A and B, 256 each | 200 |

## Transmit power

Every MIKA and KITSUNE firmware has the same three, and no others: **Low** 1 W, **Medium** about half of High but 2.5 to 4.5 W, **High** all
the radio has. This is the rule for new versions and new radios too.

| 2 m / 70 cm | Low | Medium | High |
|---|---|---|---|
| RT-752 | 1 / 1 W | 4.5 / 4.25 W | **11.5 / 8.5 W** |
| RT-890 | **1.1** / 1 W | **2.5 / 2.8 W** | **4.5 / 3.7 W** |
| UV60D | 1 / 1 W | 2.5 / 2.5 W | 5 / 5 W |
| RT-4D, FM | 1 / 1 W | half of High | not measured yet |

Bold: measured on one radio. The others are calculated and wait for a meter. Two exceptions: DMR on the RT-4D has only Low and High,
because its DMR module knows only these. GMRS channels 8 to 14 always get half a watt at most, narrow (FCC 95.1767).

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
| Scan | Goes on when the signal ends. The lamp flashes meanwhile; "Scan lamp" switches that off |
| VOX, roger beep, weather alert, automatic key lock | Off |
| FM broadcast | 40 stations with names, 87.5 to 108 MHz. RDS on the RT-752; the FM chips of the other three have none |

## New in CPS 2.34

- All radios: hold PTT and switch on for the update mode. New on the RT-890 and RT-752. To install MIKA v3.1 on the RT-890, hold both side
  keys one last time
- All radios: the lamp flashes green while this program reads, red while it writes, and green while the radio scans. "Scan lamp" in the
  radio's menu and on the Settings page switches the last one off
- RT-890: the lamp also flashes during the update. On the other three the maker's loader does the update, and its lamp can't be changed
- RT-752: MIKA reads and writes the memory itself, and its screen says PC LINK
- RT-752: MIKA v2.0. RT-890: MIKA v3.1. UV60D: KITSUNE v2.4. RT-4D: KITSUNE v2.7

## New in CPS 2.33

- All radios: the same buttons and the same settings, see "Buttons and settings" in the README. The new firmware sets them once at its
  first start, so buttons and settings you had changed go back to the standard. Squelch, channels, zones and FM stations stay
- All radios: 40 FM stations with names, also on the RT-4D, which has the FM memory page now
- The Settings and Buttons pages have the same groups, names and order for every radio. The RT-890 has a Buttons page too
- RT-752: MIKA v1.9. RT-890: MIKA v3.0. UV60D: KITSUNE v2.3. RT-4D: KITSUNE v2.6
- RT-890: the menu has the order and the names of the other radios, so its numbers have changed
- RT-4D: a weather radio for the seven NOAA channels, and the menu has the groups and names of the other radios

## New in CPS 2.32

- All radios: three powers, Low, Medium and High, and nothing else. Low is 1 W, Medium about half of High, High all the radio has
- RT-752: MIKA v1.8. RT-890: MIKA v2.9. UV60D: KITSUNE v2.2. RT-4D: KITSUNE v2.5. All four have the new powers
- RT-890: Medium is new. The menus and settings for the strength of low power are gone
- UV60D: User and the five finer low powers are gone. Channels that had them are on Low
- RT-4D: Medium is new on FM. DMR has Low and High only, because the DMR module knows only these
- RT-4D and UV60D: GMRS channels 8 to 14 transmit narrow with half a watt at most, as the RT-752 and RT-890 do

## New in CPS 2.31

- UV60D: KITSUNE v2.1 has the menu of the other radios: the same order, names and plain values, 34 items instead of 83. The rest is
  behind "More settings"
- UV60D: automatic repeater shift, receive lamp and menu time out, as on the RT-752. A frequency stays exactly as it was typed, and
  what the menu changes on a channel is kept
- UV60D: the compander, the DTMF up and down codes, PTT ID and the DTMF decoder are gone. Cross band and sending DTMF codes stay
- UV60D: the Settings page has the new order and numbers

## New in CPS 2.30

- RT-890: MIKA v2.8. Wide and Narrow work: before, both used the same very narrow filter
- RT-890: low power starts at about 1.1 W on 2 m and 1.4 W on 70 cm, as measured
- RT-890: GMRS channels 8 to 14 transmit narrow with about 0.4 W, as the FCC's rules ask

## New in CPS 2.29

- RT-752: MIKA v1.7. More power on GMRS channels 8 to 14: about 0.4 W instead of 0.11 W, still within their half watt

## New in CPS 2.28

- RT-890: MIKA v2.7. Low power can be set for VHF and UHF, in menus 84 and 85 or on the Settings page
- RT-890: 1.25 m is receive only, because the radio puts out just 0.07 W there

## New in CPS 2.27

- RT-752: MIKA v1.6. GMRS channels 8 to 14 transmit with half a watt and narrow, channels 1 to 7 with mid power at most, as the FCC's rules ask

## New in CPS 2.26

- UV60D: a **Settings** page with every setting of the radio, the start text included, a **Buttons** page for what
  each button does pressed and held, and a **Zones** page. They need KITSUNE v2.0 on the radio
- UV60D: KITSUNE v2.0 works like the other radios. Each key held down does what is printed on it, the star key scans, EXIT changes
  between channels and VFO, and a scan ends where it is
- UV60D: zones keep the Up and Down keys, the channel list and the scan inside a group of channels. All channels is always there

## New in CPS 2.25

- All radios: FM radio has the same keys. The star key looks for the next station, `#` changes between the list and tuning, menu saves a station or takes it out (RT-4D: hold it to take one out), Up and Down step, held they look for a station
- RT-890 and UV60D: EXIT ends a scan on the station you hear, or else on the channel it is at, as on the RT-752
- RT-890: MIKA v2.6. The spectrum works like the RT-752's now, with the same keys
- RT-752: MIKA v1.5 with 30 FM stations with names, and an FM RADIO band in the spectrum
- UV60D: KITSUNE v1.3 with 20 FM stations with names, a calmer spectrum and the new end of a scan
- FM memory page for the RT-752 and the UV60D too

## New in CPS 2.24

- RT-4D: a DMR users tab. It gets the whole user list from RadioID.net, packs it so that every user fits, and writes it to the
  radio. A DMR call then shows call sign, first name, and city with state and country. Needs KITSUNE v2.4 on the radio
- RT-4D: KITSUNE v2.4, which reads that list. It includes the FM transmit repair of v2.3

## New in CPS 2.23

- RT-752: MIKA v1.4 with VOX: speaking switches the transmitter on. Five levels, and how long it stays on
- RT-752: a recorder. It keeps the calls you receive, up to about 4 minutes 45 seconds, and plays them on the radio

## New in CPS 2.22

- RT-4D: KITSUNE v2.3 repairs FM transmit. The radio keyed up on 2 m and 70 cm, but the firmware never switched its power
  amplifier on. The receive filter for each band wasn't switched on either
- RT-4D: FM broadcast radio. Hold 0 to open it; # changes between VFO and stored stations, Up/Down step, held they search, the
  menu key stores a station
- RT-4D: the talkgroup no longer sticks when you change the channel during a DMR call
- RT-4D: every channel shows its number, also with two channels on the screen

## New in CPS 2.21

- RT-752: MIKA v1.3. No more random call letters on the FM page when a station has no RDS or is weak

## New in CPS 2.20

- RT-752: MIKA v1.2. Themes and other settings are saved at once, so they are kept when the radio is switched off right after a change

## New in CPS 2.19

- RT-752: MIKA v1.1. When the scan stops on a station, the knob or UP and DOWN go on scanning in that direction, and EXIT ends the scan there
- RT-752: RDS names change as a whole, and the text is complete sooner

## New in CPS 2.18

- RT-4D: KITSUNE v2.2. Radio Test shows the DMR module's version correctly, stays still in dual standby, and always shows the
  FM power levels and KITSUNE's version

## New in CPS 2.17

- RT-4D: KITSUNE v2.1 with high and low power on FM, taken from the levels the factory stored in each radio. Before, FM always
  sent at one low level. Not yet measured on a real radio

## New in CPS 2.16

- RT-752: MIKA v1.0 with a repaired spectrum. It waits until the signal meter has settled, so the picture stands still
- RT-752: the scan shows every channel, not only every fourth one
- RT-752: transmits on 1.25 m (222 to 225 MHz), and receives 33 cm and 23 cm. Channels up to 1300 MHz can be saved
- RT-752, RT-890, UV60D: the 70 cm band of the spectrum is 420 to 480 MHz. MIKA v2.5 and KITSUNE v1.2

## New in CPS 2.15

- RT-4D: KITSUNE v2.0 with new screens in large, bold letters: four menu rows at a time, both channels at the same size, and the
  one that receives or transmits white on black
- RT-4D: a spectrum in the radio's menu, or on a key of your choice on the Buttons page
- RT-4D: a Radio Test page in the radio's menu that shows which part of the radio answers

## New in CPS 2.14

- RT-752: MIKA v0.9 with RDS. The FM page shows the station's name, call letters and text. A full battery shows 100 %
- RT-752: zones are chosen from a list, with All channels at the top
- RT-4D: Write radio always adds a zone "All channels" with every channel, next to your own zones

## New in CPS 2.13

- RT-752: MIKA v0.8 with real FM broadcast. The radio has an FM chip that Radtel's firmware keeps hidden. Hold 0 to listen
- RT-752: ten FM presets on the Settings page

## New in CPS 2.12

- RT-752: MIKA v0.7. Repairs the battery sign, which also kept the radio from transmitting. One knob click is one step, and nothing flashes during a scan
- RT-752: FM broadcast is out again. The receiver in this radio can't take in such wide signals
- All radios: GMRS counts as allowed, like the ham bands. The GMRS button adds its 30 channels, or lets the ones you have transmit
- UV60D: KITSUNE v1.1 transmits on GMRS from the VFO too

## New in CPS 2.11

- RT-4D: KITSUNE v1.6. Read radio and Write radio work while the radio is simply switched on, with no key to hold. Up to v1.5,
  keep holding DOWN: without it the cable can make those versions transmit
- RT-4D: a **Buttons** page: what the side keys do, pressed and held, and what holding 0 to 9 does
- RT-4D: Settings also has dual standby, scan mode, scan dwell and busy lock

## New in CPS 2.10

- RT-752: MIKA v0.6 with 999 channels instead of 512. Your channels are copied into the new list when it first starts
- RT-752: a Zones page. Ten zones with names keep the knob, the channel list and the scan inside a group of channels
- RT-752: vibration when a signal comes, three ways to resume a scan, and automatic repeater shift

## New in CPS 2.9

- RT-752: MIKA v0.5. The audio works now: earlier versions never switched the radio chip's audio output on
- RT-752: the keys match what is printed on them (hold the star key to lock, # for channels or VFO), and FM broadcast with ten presets

## New in CPS 2.8

- RT-4D: KITSUNE v1.5. The four-squares key opens the menu on a tap, and the keys, screen and menu are laid out as in the
  radio's own manual. Your settings and channels stay
- RT-4D: a **Settings** page with the settings of the radio's menu, side keys and DMR ID included. It needs KITSUNE v1.5 on the
  radio
- RT-4D files now hold the settings too, which makes them 1 KB longer. **Save without settings** makes one for RT4D Editor

## New in KITSUNE v1.5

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

## New in CPS 2.7

- After an update, a message says that it worked, what is new, and which radio firmware is new

## New in CPS 2.6

- RT-752: a Settings page and a Buttons page. You choose what each button does, pressed and held
- RT-752: MIKA v0.4, which the Buttons page needs. Your settings and channels stay

## New in CPS 2.5

- Open, Save, Read radio and Write radio are on the left now, just above the Channels tab

## New in CPS 2.4

- **Update button**: gets the newest program and radio firmware from here, checks it, and starts it. macOS doesn't ask again

## New in CPS 2.3

- **KSUN UV60D** (the same radio as the Quansheng UV-K5): channels, names and scan lists, CHIRP's .img files, a backup of the whole
  memory, and **KITSUNE v1.1**, a new firmware for it. The calibration and the settings are never written

## New in CPS 2.2

- RT-752: MIKA v0.3. It repairs v0.1 and v0.2, which left the screen dark and the vibration motor on. To install over those two,
  hold PTT and both side keys while switching the radio on

## New in CPS 2.1

- **Write radio** sends every change, settings included. There is nothing to choose any more
- The version is at the top, beside the name, and in the title of the browser tab
- RT-890: MIKA v2.4; its menu 80 is now called Scan List, and the menu closes by itself after 20 seconds
- RT-752: MIKA v0.2, and one list of 512 channels instead of two sides of 250

## New in CPS 2.0

- The channel list shows every slot of the radio, empty ones too. Mark several channels with the ticks, Shift or the Command key to
  move, delete or change them together, or drag them to another place. Zones and scan lists follow. **Undo** takes back up to 40 steps
- RT-890: MIKA v2.3, and an **FM memory** page: 30 broadcast stations with names, which `#` shows on the radio

## New in CPS 1.9

- **Radtel RT-752**: channels of both sides, full backup, and MIKA v0.1, the first test version of a new firmware for it. The full
  backup also brings the old firmware back

## New in CPS 1.8

- RT-890: every setting of the radio's menu, scan list names, FM stations with names, and MIKA v2.2
- Both radios: a channel added outside the US amateur bands and GMRS is set to receive only. **Allow** changes that for one channel;
  **Others to receive only** does it for the channels that are there already
- One set of twelve color themes for every radio with a color screen: [cps/radios/THEMES.txt](cps/radios/THEMES.txt).
  The RT-4D's screen is black and white

## New in KITSUNE v1.4

- The transmitter is switched off in every fault: a crash, a DMR module that stops answering, a task that hangs. In v1.3 it
  could stay on the air
- After you transmit, a channel with an RX tone receives correctly again without changing channels
- A caller's name can no longer be garbled while a setting is being saved
- Monitor on the upper side key and in the quick menu; the three side keys can be changed in Settings > Keys
- Mic gain works on FM. Menu entries that did nothing on this radio, and all leftovers of other firmware, are gone

Settings and channels of v1.3 are kept.

## DMR

- Transmit and receive through repeaters and simplex: talkgroups, private calls, all calls
- Caller names from your contacts and the radio's own address book
- Digital monitor, three powers on FM and two on DMR, DMR in the VFO, dual watch

## What it can't do

FM has one, low, transmit level. No encrypted DMR (channels with a key stay receive only) and no DMR text messages. DMR
hasn't been tried on the air yet: make the first call on low power to a parrot or somebody nearby.
[source/KITSUNE.md](source/KITSUNE.md) lists all changes and limits.

Transmit only where you are licensed to.

## Build it yourself

- `source/build.sh` fetches RadioFoundry, applies `kitsune-2.7.patch` and builds the firmware. With clang 18 the result is
  the same file as the download, byte for byte.
- `cps/build.sh` makes the .dmg.
- To add a radio to the program, see [cps/radios/README.txt](cps/radios/README.txt).

## License

MIT. The firmware is based on [RadioFoundry](https://github.com/radiofoundry/radiofoundry): `LICENSE`, `AUTHORS` and
`CONTRIBUTORS` are theirs. The RT-4D port and the DMR module's start-up order are KC1WSO's work there. The MIKA firmware and the UV60D's KITSUNE inside the Mac program are under the Apache License 2.0; their license and notices
are in `cps/licenses/`.
