<img src="images/icon.png" width="128" alt="KITSUNE">

# KITSUNE v2.28 for the Radtel RT-4D

Free, open-source firmware for the Radtel RT-4D, based on [RadioFoundry](https://github.com/radiofoundry/radiofoundry). Independent and unofficial: not made or
endorsed by Radtel, RadioFoundry or REFW.

**This is a personal project.** Anyone is welcome to use it, at their own risk. It is finished for now (December 28, 2026): everything on this page is in v2.28.

> **Looking for the Mac program?** KITSUNE CPS has its own page now: [KITSUNE-Amateur-Radio-CPS](https://github.com/DarthShibas/KITSUNE-Amateur-Radio-CPS).
> A copy you have already gets there by itself with its next update.

> **How far it is tested.** It runs on two real radios: FM on the air and DMR through a hotspot, both ways and with clear audio, FM broadcast, squelch, scanning, zones, reading, writing,
> updating, and the contrast setting. DMR through a repeater hasn't been tried. Make the full backup first. Try receiving first, then transmit briefly on low
> power into a dummy load or a good antenna.

![KITSUNE on the RT-4D: receiving, a DMR channel, spectrum, weather radio, FM broadcast, menu](images/screens.png)

## Highlights

- **DMR** through repeaters and simplex, with caller names, talkgroups, private and all calls, a digital monitor, and DMR in the VFO
- **Large, clear screens** in a typeface drawn for this panel, with adjustable brightness and contrast
- **1024 channels.** All Channels is always the first zone, so no channel needs one. Your own zones come after it,
  with up to 200 channels each, and KITSUNE CPS can choose the one the radio starts in
- **Scanning** keeps A and B on the screen, and Up and Down choose the direction
- **Spectrum**, a **weather radio** for the seven NOAA channels, and **FM broadcast** with 40 stations with names
- **All DMR users** from RadioID.net fit into the radio, so a call shows who it is
- **The same buttons, settings and powers** as every MIKA and KITSUNE radio. The buttons can be changed
- **Hold PTT and switch on** to update. The lamp shows reading, writing and scanning
- The transmitter is switched off in every fault: a crash, a DMR module that stops answering, a task that hangs

## New in v2.28

- **Contrast is 4 as standard,** instead of 8. On a real radio 8 still showed gray dots in the background, and 4 looks better
- A contrast you have chosen yourself stays. To change it: Menu, Screen, Contrast, 1 to 15. The screen changes while you press UP and DOWN; the menu button keeps it, EXIT leaves it as it was
- Nothing else changed

All versions are in [CHANGELOG.md](CHANGELOG.md).

## Install

1. Get [KITSUNE CPS](https://github.com/DarthShibas/KITSUNE-Amateur-Radio-CPS) for the Mac and choose **Radtel RT-4D**. The firmware is in it; the file alone is
   [KITSUNE_v2.28_RT-4D.bin](firmware/KITSUNE_v2.28_RT-4D.bin).
2. Open **Firmware** and make the full backup, with the radio switched on normally.
3. **Update mode:** switch off, hold **PTT**, and switch on. The screen stays dark or blank: that is Radtel's own loader.
4. Choose **Install KITSUNE v2.28**.
5. Switch the radio off and on. The first start takes a few seconds longer, while it copies your channels.

If gray dots show in the background, or the letters are pale, change **Contrast** in Menu, Screen: lower for the dots, higher for the letters. These screens differ a little from radio to radio.

If the first start says **"Memory in use"**, another firmware has left data in the area KITSUNE needs. Make the full backup if you haven't yet, then hold 1 to clear it. EXIT starts
without it, and then nothing is saved.

**If an update broke off**, do the same again. The update mode is in a protected part of the chip that no firmware replaces, so an update can always be repeated.

**Going back:** in the same place, choose **Install another .bin** and take the file of REFW or of Radtel's own firmware. KITSUNE leaves the original channels and the calibration as they are.

## Buttons and settings

These are the standard ones. The Buttons page of KITSUNE CPS and Buttons in the radio's menu change most of them.

| Button | Press | Hold |
|---|---|---|
| Side key 1, upper | Power | Spectrum |
| Side key 2, lower | Weather | Monitor |
| Four squares | Menu; OK in it | |
| Green | OK; on a DMR channel, the list of who to call | |
| Orange, EXIT | Back; on the main screen, switch between A and B | |
| `*` | Scan | Lock the keys |
| `#` | Channels or VFO; in FM broadcast, station list or frequency | Quick settings: power, squelch, tone, monitor |
| 0-9 | Channel by number or name, or a frequency | 0 FM broadcast, 1 scan, 2 switch A/B, 3 channels or VFO, 4 copy the channel to the VFO, 5 weather, 6 power, 7 FM or DMR in the VFO, 8 reverse, 9 call back (DMR) |

Held while switching on: PTT is the update mode, UP copies the original channels again.

As it comes: transmit time limit 3 minutes, light 30 seconds, dual watch, quiet tail and battery saver on, automatic key lock off, contrast 4 of 15. A scan goes on when the signal ends, and the
lamp flashes meanwhile. The radio makes no beeps or voice prompts yet, and KITSUNE CPS says so. All settings are in the radio's menu and in KITSUNE CPS, with the same names.

## Transmit power

| | Low | Medium | High |
|---|---|---|---|
| FM, 2 m | **0.86 W** | **3.0 W** | **5.8 W** |
| FM, 70 cm | **1.05 W** | **1.88 W** | **3.6 W** |
| DMR | **1.65 W** | none | **5.4 W** |

Low is 1 W, Medium half of High, and High all the radio has, as on every MIKA and KITSUNE radio. Nothing else can be chosen. Bold: measured on one radio. DMR has only two, because its
module knows only these. Radios of one kind differ: a second one made 2.9 W on 2 m on Low and 0.86 W on 70 cm. With a watt meter and a dummy load you can correct Low there: Menu > Radio
Test, hold PTT, Up or Down, and MENU saves it.

## When it transmits

- On 136 to 174 and 420 to 480 MHz only
- GMRS channels 8 to 14 send next to nothing: the amplifier starts all at once there, with 1 W or more, and half a watt is allowed
- Channels outside the US amateur bands and GMRS are set to receive only when KITSUNE CPS adds them. You can change that for each channel
- Channels with an encryption key are receive only
- In every fault the transmitter goes off

Transmit only where you are licensed to.

## What it can't do

- No encrypted DMR and no DMR text messages
- DMR has Low and High only: its DMR module knows only these
- No VOX: the microphone doesn't reach the processor. No RDS: the FM chip has none
- DMR was tried through a hotspot, with clear audio, but not through a repeater: there was none to try it on. If you have one, please tell how it went

## Build

`source/build.sh` fetches RadioFoundry, applies `kitsune-2.28.patch` and builds the firmware. With clang 18 the result is the same file as the download, byte for byte. Checksums are in
`SHA256SUMS`. `source/tools-kitsune/emu4d.c` runs a firmware image on the computer.

[source/KITSUNE.md](source/KITSUNE.md) describes how the firmware works, and [source/HISTORY.md](source/HISTORY.md) how it got there.
`tools/check_page.py` checks that this page belongs to the current version.

## The other radios

| Radio | Firmware |
|---|---|
| The Mac program for all of them | [KITSUNE-Amateur-Radio-CPS](https://github.com/DarthShibas/KITSUNE-Amateur-Radio-CPS) |
| Radtel RT-752 | [MIKA-RT-752](https://github.com/DarthShibas/MIKA-RT-752) |
| Radtel RT-890 | [MIKA-RT-890](https://github.com/DarthShibas/MIKA-RT-890) |
| Radtel RT-4D | [KITSUNE-RT-4D](https://github.com/DarthShibas/KITSUNE-RT-4D) |
| KSUN UV60D (Quansheng UV-K5) | [KITSUNE-UV-60D](https://github.com/DarthShibas/KITSUNE-UV-60D) |
| MIKA ATS25X1, a receiver | [MIKA-ATS25X1](https://github.com/DarthShibas/MIKA-ATS25X1) |

## License

MIT. The firmware is based on [RadioFoundry](https://github.com/radiofoundry/radiofoundry): `LICENSE`, `AUTHORS` and `CONTRIBUTORS` are theirs. The RT-4D port and the DMR module's start-up
order are KC1WSO's work there.
