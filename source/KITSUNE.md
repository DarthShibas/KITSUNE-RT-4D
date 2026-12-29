<!-- SPDX-License-Identifier: MIT -->
# KITSUNE v2.29 for the Radtel RT-4D

How the firmware works, for people who want to change it. How to use it is on the
[front page](https://github.com/DarthShibas/KITSUNE-RT-4D); what each version changed is in `source/HISTORY.md` there.

Based on [RadioFoundry](https://github.com/radiofoundry/radiofoundry), MIT licensed (branch of pull request 1848, the
RT-4D port by KC1WSO, commit 723cfc04). KITSUNE is an independent build, not a RadioFoundry release. No code from REFW,
from Radtel's firmware or from any GPL project is in it. `LICENSE`, `AUTHORS` and `CONTRIBUTORS` are RadioFoundry's.

## What was tried where

| On real radios (two RT-4D, DMR module 1.2.0.32) | In the emulator only |
|---|---|
| FM on the air and DMR through a hotspot, both ways and with clear audio; caller names from the packed user list; FM broadcast; squelch on FM and AM; scanning; zones; reading, writing and updating; clearing another firmware's data; the contrast setting | DMR through a repeater |

## Where things are

| | |
|---|---|
| `boards/rt4d/radio_rt4d.c`, `rf_rt4d.c`, `cal_rt4d.c` | The transceiver, its front end, power and squelch from the factory's calibration |
| `boards/rt4d/dmr_module_rt4d.c`, `core/dmr/call/dmr_call_module.c` | The DMR module and the calls through it |
| `boards/rt4d/bcast_rt4d.c`, `core/ui/ui_bcast.c` | FM broadcast |
| `boards/rt4d/flash_rt4d.c`, `kitsune_store.c` | The memory chip, and the copy of the channels in it |
| `boards/rt4d/kitsune_link.c`, `kitsune_set.c` | The cable, and the settings over it |
| `boards/rt4d/addressbook_rt4d.c` | All DMR users, packed |
| `core/radio/spectrum.c`, `core/ui/ui_spectrum.c` | The spectrum: the radio task measures, the screen finds the peaks |
| `core/ui/ui_screens.c`, `ui_dual.c`, `ui_weather.c` | The screens (`CONFIG_HOME_CLASSIC`), in KITSUNE Block (`tools/blockfont.py`) |
| `core/input/keyassign.c` | What the buttons come with |

## Receiving

The BK4819's output pins, register 0x33, switch the front end. PA10 takes the power control to the 2 m amplifier (high) or the 70 cm one
(low), on DMR too.

| Register 0x33 | Below 240 MHz | Above |
|---|---|---|
| Receive | `0x0102` | `0x0110` |
| Transmit, once the carrier is up | `0x0104`, then `0x010C` | `0x0120`, then `0x0128` |
| After PTT | `0x0108`, `0x0100` | the same |

It receives 108 to 600 and 840 to 960 MHz, AM from 108 to 137 MHz.

**Squelch** is the transceiver's own (register 0x0C, bit 1): enough signal, little enough noise and few enough glitches. The lines come from
the factory's tables, one value every 5 MHz (`rt4d_cal_squelch()`). Level 1 to 9 opens at the noise table + 6 ... -2 and the signal table
+ 2, 4, 6, 8, 12, 18, 24, 30, 36 (half dB), and closes 6 units later. AM works the same way, and stays open up to half a second when
deep modulation lifts the noise. Radio Test, second page (`*`), shows the readings.

**Scanning** runs in the selected half of the main screen (`ui_dual_scan()`); dual watch goes on when it ends. Up and Down set the direction.

## Transmitting

FM transmits on 136 to 174 and 420 to 480 MHz. The level goes into register 0x36: four times the factory's level, the amplifier's bias, in the
high byte, and the chip's own output in the low one.

| FM | Low | Medium | High |
|---|---|---|---|
| 2 m | 54 % of the factory's high | 67 % | 100 % |
| 70 cm | 96 % of the factory's low, the chip's output at 3 of 7 | 57 % of its high | 100 % |

Measured on one radio: 0.86, 3.0 and 5.8 W on 2 m, 1.05, 1.88 and 3.6 W on 70 cm. A second one made 2.9 and 0.86 W on Low. Radio Test
can correct Low for one radio with a watt meter
(`rt4d_power_trial()`); it is saved in that radio, and KITSUNE CPS neither shows nor copies it.

GMRS channels 8 to 14 (467.5625 to 467.7125 MHz) go out narrow and with next to nothing: half a watt is the limit (FCC 95.1767), and there the
amplifier starts all at once with 1 W or more, at a point that isn't the same on two radios.

On DMR the module keys the transmitter and knows only low and high: 1.65 and 5.4 W on one radio. A channel set to medium is on low.

A typed frequency counts once it is taken: after eight digits, or 2 seconds after five or more. PTT doesn't transmit before that
(`ptt_block()`, `core/ui/ui_app.c`).

**The transmitter goes off in every fault:** within about 2 ms after a crash, after about 1.4 s when the DMR module stops answering, and the watchdog
restarts the radio after about 15 s when a task hangs.

## DMR

Through the HF6853 module's own firmware, as the factory firmware does.

| Part | What it does |
|---|---|
| Transmit | Group, private and all calls, through repeaters and simplex, with the channel's timeslot and color code. A repeater that doesn't answer is asked twice, then the screen says so |
| Receive | The channel's receive group list, the talkgroup PTT goes to, and private calls to you, checked by the module and again by the firmware |
| Digital monitor | Every call on the channel's timeslot and color code |
| Names | From the contacts, then from the list of all users |
| Reply | PTT answers the last caller for the "Call hold time". Changing the channel ends that |
| Hand-over | The BK4819 belongs to the module in DMR and to the processor in FM; the pins are released before the other side starts |

The first DMR channel after switching on takes about two seconds until the module has started. The frame order comes from RadioFoundry's later
RT-4D work by KC1WSO (MIT) and from watching what other firmware sends to the module in an emulator.

**All DMR users:** IDs as differences, call signs as numbers in base 37, names and places from tables with the most frequent first, about 9
bytes a user. At 0x400000, where the factory's address book was; its first page is written last, so a broken-off transfer leaves no list
rather than a wrong one.

## FM broadcast

The BK1080, 87.5 to 108 MHz. PC15 low gives it its supply, high gives it to the transmitter: 20 ms before the first word to the chip, and 10 ms
back before anything can transmit. No RDS: the chip has none. The 40 stations are at 0x330000.

## Spectrum

One whole band at a time, in channel steps, scanned once from its lower to its upper end; each of the 128 columns has the strongest of its steps. The transceiver's meter comes to rest
some milliseconds after each step: how long that takes is measured in three places first, on every band. Its gain is fixed meanwhile (register 0x7E bit 15), or the levels couldn't
be compared. FM RADIO is measured and played by the BK1080. A peak is played from just below the line on, until it is 5 dB below it for half a second. On a DMR channel the module gives the
transceiver back meanwhile, as for the weather radio. PTT ends it. The bands are the ones it receives, so 10 m, 6 m and 23 cm are missing here.

## Memory

| Where in the 16 MB chip | What |
|---|---|
| 0x000000, copy at 0x001000 | The factory's calibration. Only read |
| 0x002000 to 0x084FFF | Settings, channels, zones, contacts and groups in the layout of REFW beta 41 and later. Written by KITSUNE CPS only |
| 0x280000 to 0x331FFF | KITSUNE's own: settings, its copy of the channels, stations |
| from 0x400000 | The DMR users |

`flash_rt4d.c` refuses every write outside of these. The channels are copied on the first start, after a write from the computer, and with UP held
while switching on. If 0x280000 holds something KITSUNE didn't write, the start asks before it clears it (`ask_clear()`, `boards/rt4d/board.c`).

**Zones:** the first is always "All Channels", up to 1024, looked up in the map of used channels (`codeplug_zone_ch()`). The others hold up to 200, in
records of 80 marked with 0x01 in the name of each further one; there is room for 68 records. A zone of more than 80 can't be changed on the
radio.

## The screen

A UC1701 or ST7565 kind of panel, 128 x 64 (`boards/rt4d/display_rt4d.c`), resistor ratio 0x25, bias 1/9. Its voltage, command 0x81, is 12 + the contrast of 1 to 15; 4 is the
standard, chosen on a real radio. Panels differ: with too much, the dots that are off show too. The original firmware sends its own contrast setting + 13, Dual Tachyon the same setting + 5. The menu
shows a contrast while it is being changed. Panel commands and pictures come from the same task, so they never mix.

## The cable

115200 baud, blocks of 1 KB; `boards/rt4d/kitsune_link.c` describes the packets. The radio only has to be on: a program's first request restarts it
into the link, with the transmitter off. PTT shares the pin with the cable and counts only when the line is low without a break that a byte has.

Settings: read block `52 4B 53`, write region `A5 00 00`: `KSET`, version 1, the count, two spare bytes, then four bytes a setting: number, 0,
value (signed, least significant byte first). `boards/rt4d/kitsune_set.c` has the numbers and ranges. 43 is the zone the radio
starts in: 0 All Channels, then the zones that have a channel, in their order. Another one than the radio is in puts it on that zone's first channel. 44 is the contrast. Stations: `52 4B 46`, and region `A7`.

In the codeplug a medium channel is a low one with `M` in its byte 31, so other programs see low.

## What it can't do

No encrypted DMR: a channel with a key stays receive only, so it can't go out in the clear by mistake. No DMR texting, talker alias or
roaming. No beeps, no VOX (the microphone doesn't reach the processor), no P25 or NXDN, no SSB.

## Keys at power on

PTT: the factory loader's update mode. UP: copy the channels again.

## Build

`source/build.sh` makes the released file, byte for byte, with clang 18 (`-Oz`) and the small C library in `tools-kitsune/`. That folder also has the
emulator the firmware is tried in (`emu4d.c`). In the source tree by itself: `make BOARD=rt4d`.

## Third-party parts

FreeRTOS (MIT), CMSIS headers (Apache-2.0), Spleen font (BSD-2-Clause). The place of the calibration table was found in the documentation of the
GPL program rt4d-programmer (F4JCF, EA1NK); none of its code is used.
