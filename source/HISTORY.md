<!-- SPDX-License-Identifier: MIT -->
# KITSUNE for the Radtel RT-4D: how it got here

What each version changed inside, and what was measured or found out on the way, newest first. Each part describes its own version and may
be out of date since. How the firmware works now is in [KITSUNE.md](KITSUNE.md); the short list for users is [CHANGELOG.md](../CHANGELOG.md).

## v2.29

**The spectrum of the other radios.** Up to now it was 64 steps around the channel, without sound, a level or bands. `core/radio/spectrum.c` is new and replaces the sweep in `radio_task.c`: it scans a band
once, channel step by channel step, and then plays the peak that was chosen. `core/ui/ui_spectrum.c` finds the peaks and has the keys. In `hal_radio_t`, `scope*()` take the place of `level_at()`. They hold
the chip's gain still while they measure, wait until its meter has settled (measured on every band), and use the same way of taking the transceiver from the DMR module as the weather radio. That is why
it opens on DMR channels too. The band FM RADIO is measured with the BK1080, 60 ms for each station. In the emulator a scan of 2 m takes about 3 seconds and 70 cm 20, with a meter that needs 8 ms.

## v2.28

**The standard contrast is 4** (voltage 0x10), chosen on a real radio, where 8 still showed the dots that are off. `UI_CONTRAST_STANDARD`, and `CONTRAST_START` until the settings are read.

## v2.27

**Contrast.** A photo of a real radio showed the dots that are off as gray. The port sent the panel a fixed voltage, 0x1A, and called it the panel's own standard. In the emulator, Dual
Tachyon sends its LCD Contrast setting + 5 with the same resistor ratio and bias, where the original firmware sends + 13: with one stored value it drives the panel 8 steps lower. The
voltage is now 12 + `settings_t.contrast` (new at the end, 1 to 15, 0 for the standard of 8), so 0x14 instead of 0x1A, and 14 is what it was. `hal_display_t.set_contrast` is new.
The UI task sends it, with the value being tried in the menu (`ui_setting_edited()`), and never during a picture. The computer's restart keeps the contrast in memory like the brightness, so
its screen looks the same. Over the cable it is setting 44. The value the other firmware stored isn't taken over: which of the two wrote it can't be told, and they mean different
voltages by it.

## v2.26

**The zone over the cable.** Setting 43 is the zone the radio is in, which is also the one it starts in: 0 All Channels, then the zones with a channel, as
`codeplug_zone()` counts them. Until now the program could write zones but not choose one. The same number changes nothing. Another one puts the
selected side on the first channel of that zone, out of the VFO. A number without a zone ends in All Channels (`select_position()`).

## v2.25

**Scanning keeps the A and B halves.** A scan ended dual watch, so Home went to one large channel. Now the scan runs in the selected half
(`ui_dual_scan()`, `core/ui/ui_dual.c`), and dual watch goes on when it stops, with the channel it stopped on. If that is the other half's channel, the other
half is selected.

**Up and Down while scanning** go on scanning, in that direction, also from a channel with a signal. They used to stop the scan.

**AM squelch.** On AM only the signal's strength counted, and the noise of the air band was over that line, so AM channels were open and held a scan. The
chip's own verdict decides now, with noise and glitches, as on FM; a carrier quiets the noise it measures. Deep modulation may lift the noise for up to half
a second without closing it. Tried in the emulator with made-up noise, not on the air yet.

## v2.24

**Three fixed powers**, as on every KITSUNE and MIKA radio, with nothing to set: Low 1 W, Medium half of High, High all the radio has. Medium on 70 cm goes
from 2.9 to 1.8 W for that, reckoned from the measurements and not measured yet. Radios differ: on Low the same setting made 0.86 and 2.9 W on 2 m, and
1.05 and 0.86 W on 70 cm, on two of them. Who wants to can still correct Low for 2 m and 70 cm on Radio Test, and what was saved with v2.20 to v2.23 stays.

**GMRS 8 to 14** send next to nothing. At 467 MHz the amplifier starts all at once, with 1 W or more, at a point that isn't the same on two radios, and half
a watt is allowed. The extra ranges B to F for finding it are gone again.

## v2.23

**Range D goes on to D47**, the highest bias there is, and E and F are new, with one of the chip's two output stages at 1 and the other at 0. On the second radio
at 467.6125 MHz C jumps from 0.00 W (C15) to 1.01 W (C16), and D rises without a jump, to 0.10 W at D36.

## v2.22

**Two more ranges for Low**, C1 to C36 and D1 to D36, with the chip's output at 1 and 0 of 7. EXIT goes through all four. On the second radio at
467.6125 MHz the first one jumps from 0.15 W (step 38) to 1.51 W (39), and B from 0.07 W (B5) to 2.0 W (B10), then 1.88, 2.21 and 3.21 W (B15, B20, B25).
Whether C or D has something between isn't known yet.

## v2.21

**Finer steps for Low.** On the second radio v2.20 gave 0.11 W with step 19 and 1.58 W with step 20 at 467.6125 MHz: the amplifier starts all at once
there. The steps on 70 cm and GMRS are half as far apart now, and EXIT, while PTT is held on Radio Test, changes to a second range, B1 to B25, with less
from the chip and more bias, which should rise more gently. Not measured yet. A step saved with v2.20 is carried over: 19 is 37 now, and 29 is 57.

## v2.20

**Low power is set for each radio with a watt meter.** Two radios with v2.19 on the same settings, on Low:

| | First | Second |
|---|---|---|
| 146.520 MHz | 0.86 W | 2.9 W |
| 446.000 MHz | 1.05 W | 0.86 W |
| 467.6125 MHz | 0.41 W | 2.03 W |

So one setting can't be right for all. On Radio Test, hold PTT on an FM channel: Up and Down go through the steps, beginning near what Low is now, and MENU saves
the step in this radio (`low_step`, `core/settings/settings.h`; `rt4d_power_trial()`, `boards/rt4d/radio_rt4d.c`). There is one for 2 m, one for 70 cm
and one for GMRS 8 to 14, where the limit is half a watt. Until one is set there, those channels start far down, where the first radio made
nothing at all. It is a calibration, so KITSUNE CPS neither shows it nor writes it into another radio. The steps are numbered anew: step 16 of v2.15 to
v2.19 is step 29 on 70 cm and GMRS.

**The channel's number** is under the A or B, so the name has the whole line.

The second radio also had old data in KITSUNE's memory area, and clearing it with v2.19 worked.

## v2.19

**"Memory in use".** KITSUNE keeps everything in 0x280000 to 0x331FFF of the memory chip. That was blank on the first radio, and not on the second one
it was installed on, which had run another firmware. KITSUNE never erases what it didn't write, so up to v2.18 it showed "Memory in use" for 2.5 seconds
and went on with its built-in channels, at 10 % brightness, and without saving. Now it asks (`ask_clear()`, `boards/rt4d/board.c`) and shows the
address where the old data begins: 1 held for two seconds erases the area, and then the channels are copied as usual; EXIT, or a minute without
a key, starts without it, at full brightness, and the next start asks again. What the data is isn't known. The full backup of KITSUNE CPS
has it, as long as it is made before the area is cleared.

## v2.18

**Weather radio** opens on the first channel and stays there. Before, it went through all seven and stopped at the strongest; OK or `*` still
does that. The channels are called NOAA WX1 to NOAA WX7.

On a real radio now: GMRS 10 measured 0.41 W with v2.17; the squelch (v2.8), the zones (v2.16) and the talkgroup that follows the channel on a DMR
hotspot work. DMR transmit through the hotspot works too, with clear audio: 1.65 W on low and 5.4 W on high.

## v2.17

**GMRS 8 to 14 have their half watt.** Measured on one radio at 467.6125 MHz with the steps of Radio Test: 0.45 W at step 16 (bias 96, the
chip's output at 3 of 7) and 1.8 W at step 17 (output 4). Step 16 is what these channels use now, 96 % of four times the factory's low at
446 MHz. High, Medium and Low are the same there.

## v2.16

**Zones.** The first zone is always "All Channels", every channel there is, up to 1024. It takes no memory: the channel at a position is looked up
in the map of used channels (`codeplug_zone_ch()`, `core/codeplug/codeplug.c`). Up to v2.15 a zone held 80 channels: longer ones were
cut into "Name", "Name 2"..., and the "All channels" zones that KITSUNE CPS wrote, 200 each, were cut again. Those are left out now, and
a zone of up to 200 channels stays one zone: its further records are marked with 0x01 as the first byte of the name. After an update from an
older version the pieces of long zones are still there until the next write from the computer.

Zones of more than 80 channels, and All Channels, can't be changed with the radio's keys; the others can. The radio has room for 68 records
of 80 channels. The Zones page of KITSUNE CPS says so when that isn't enough, and has "Clean up zones".

## v2.15

**Radio Test's power steps work on GMRS 8 to 14 too.** v2.14 measured 1.05 W at 446.000 MHz on Low, and still nothing at 467.6125 with bias
84 and the chip's output at 3: the amplifier starts somewhere else there, and only a meter on that frequency can tell where. While
transmitting the page says the step and what it sends, "Step 0  84.3  Up/Dn": bias, and the chip's output. Steps 1 to 16 are as
in v2.14, 17 to 20 take the output from 4 to 7 at bias 96. These can be over half a watt on GMRS 8 to 14: only into a dummy load.
Letting go of PTT brings the ordinary power back, and outside Radio Test nothing has changed there.

## v2.14

**Low on 70 cm is 1 W.** Step 12 of v2.13's Radio Test, bias 96 with the chip's own output at 3 of 7, measured 1.08 W at 446.000 MHz on one
radio; Low has that setting now. GMRS 8 to 14 still had nothing with bias 64 and the same output, measured at 467.6125 and 467.6375 MHz.
They get bias 84, reckoned between the two for a little under half a watt; not measured yet.

**Radio Test** has finer steps for it: the chip's output stays at 3 of 7 and the bias goes from 66 (step 1) to 96 (step 16) by 2.

## v2.13

**A typed frequency.** Up to v2.12 the screen showed the digits, but the radio went there only after MENU or `#`; PTT before that transmitted
on the frequency from before. Now all eight digits are taken at once, and five or more after a pause of 2 seconds. While a frequency
is being typed PTT doesn't transmit: with five digits or more it tunes there and says "PTT again", with fewer it says "Not complete"
(`ptt_block()`, `core/ui/ui_app.c`).

**Power.** Measured with v2.11: 2 m 5.78, 3.01 and 0.86 W, 70 cm 3.63, 2.91 and 1.55 W, GMRS 10 nothing. On 70 cm the bias makes 1.25 to 1.55 W
anywhere from 59 to 96 and nothing at 47, so it can't set 1 W there. What is left is the chip's own output, bits 5:3 and 2:0 of
register 0x36. GMRS 8 to 14 use bias 64 % of four times the factory's low with step 3 of 7 there; not measured yet. 70 cm Low is
unchanged until it is known which step makes 1 W.

**Radio Test finds it with a watt meter:** hold PTT on an FM channel, and Up and Down go through 16 weaker settings, "FM power step 1" to
16. 1 to 8 have bias 64 and 9 to 16 bias 96, each with the chip's output from 0 to 7. Letting go of PTT brings the ordinary power back.
GMRS 8 to 14 don't take part.

## v2.12

**The FM radio looks like the one of the other radios** (`core/ui/ui_bcast.c`). `#` goes from the frequency to the station list and back,
on the same screen: the station's number, like 2/6, is at the top right, its name under the frequency, the signal as bars over MHz, and
the keys in the bottom line.

**PC LINK** (`ui_draw_link()`, `core/ui/ui_screens.c`) says "Reading and writing", as on the RT-752, RT-890 and UV60D. In the update mode the
factory's loader runs instead of KITSUNE, so its screen can't be changed.

## v2.11

**Low power** again. With the factory's levels of the measured radio known (25 low, 55 high on both bands), every reading can be set against the
bias in register 0x36 that made it:

| Bias | 2 m | Bias | 70 cm |
|---|---|---|---|
| 85 | 0.05 W | 25 | 0.00 W |
| 99 | 0.28 W | 64 / 80 / 96 | 1.48 / 1.25 / 1.43 W |
| 147 | 2.88 to 3.01 W | 154 / 173 | 2.25 / 2.68 to 2.87 W |
| 220 | 5.5 to 5.7 W | 220 | 3.35 to 3.55 W |

Low is 54 % of the factory's high on 2 m, bias 118, and 59 % of its low on 70 cm. GMRS 8 to 14 had nothing at all with v2.10 and get 47 %.
On 70 cm the output falls off steeply somewhere between 25 and 64, so these two are the least certain; not measured yet.

## v2.10

**No flash at the start.** The light came on fully for 37 ms, before the panel had been cleared, at every start, and a computer that reads
or writes restarts the radio twice. It stays off now until the set brightness is known: 0.35 s at power-on. A restart for the
computer keeps the brightness in memory (`rt4d_light_keep`, `boards/rt4d/board.c`), so the light is off for 46 ms and back as it was.

**PC LINK** with Connected, Reading or Writing below, as on the other radios (`ui_draw_link`). Since v2.0 this screen was missing.

**FM broadcast:** the top bar has the stored station's name, "FM 2 Name" in the list and "FREQ Name" by frequency. The last line is always the
signal.

**Powers**, measured on one radio with v2.9:

| | Low | Medium | High |
|---|---|---|---|
| 2 m | 0.05 W, now 45 % of the factory's high instead of 85 % of its low | 2.88 W | 5.5 W |
| 70 cm | 1.25 W, now 64 % of the factory's low instead of 80 % | 2.68 W | 3.35 W |

Both should make about 1 W; that is reckoned from the readings and not measured yet, and so is the half watt of GMRS 8 to 14, now
25 % of the factory's low.

## v2.9

Two pins, both found on a real radio and then seen on an unmodified image of a firmware that does it right, in the emulator:

**FM transmit on 2 m.** 70 cm worked, 2 m gave nothing. PA10, "UV APCOUT switch" in the hardware notes, takes the transceiver's power
control to the VHF amplifier when it is high and to the UHF one when it is low. It was left open. `rt4d_tx_band()` sets it for a
transmission, on DMR too, where the module works the transceiver but not this pin. On DMR that is an inference: the image was
only seen transmitting FM.

**FM broadcast radio.** "FM chip: no answer". PC15 low gives the BK1080 its supply, high gives it to the transmitter. It was high all the time.
The driver now sets it low 20 ms before the first word to the chip, and high again, with 10 ms to settle, before anything can transmit.

**The powers on 70 cm** after a measurement on one radio: v2.8 made 1.43 W on low, 2.25 W on medium and 3.35 W on high. Low is now 80 %
of the factory's low instead of 96, medium 79 % of its high instead of 70, and the half watt of GMRS 8 to 14 60 % of its low instead
of 78. That should make about 1 and 2.5 W; it hasn't been measured. High is all the factory's table gives. 2 m is unmeasured.

## v2.8

**FM squelch.** It stayed open on empty channels. The signal's strength alone decided, on lines chosen before v2.3 switched the receive
filters on; since then the noise of an empty channel can be over them. Now the transceiver's own squelch decides (register 0x0C, bit 1):
enough signal, little enough noise and few enough glitches, with room between opening and closing. The lines come from this radio's
factory calibration, which has them for every 5 MHz, wide and narrow (`rt4d_cal_squelch`, `boards/rt4d/cal_rt4d.c`):

| Table in a block of 112 bytes | Wide | Narrow |
|---|---|---|
| Noise, register 0x65 | 0x30 | 0x50 |
| Signal, register 0x67 | 0x40 | 0x60 |

Level 1 to 9 opens at the noise table + 6, 5, 4 ... -2 and the signal table + 2, 4, 6, 8, 12, 18, 24, 30, 36 (half dB). It closes 6 units
later. Where the tables are and what a level adds was seen by running an unmodified image of a firmware that uses them in the
project's emulator and recording the registers it writes. AM goes by the signal line alone. Radio Test, second page (`*`), shows the readings:
"SQ S116 N90 G200 shut".

**Brightness.** The setting did nothing, and neither did "Light dim/off": the light was a plain output, always on. It is TMR9's channel 2
now (`set_backlight`, `boards/rt4d/display_rt4d.c`): function 3 of PA3, not 2, and the timer's main output has to be enabled. 100 % is still
the plain output.

**The start picture** is the Shiba Inu, the same dots as on the KITSUNE UV60D.

## v2.7

The lamp flashes: green while a computer reads the radio, red while it writes (`flash()`, `boards/rt4d/kitsune_link.c`), and green while
the radio scans. RadioFoundry had the last one for other radios (`CAP_LED_SCAN_FLASH`). "Scan lamp" under Receiving switches it off;
in the settings block it is 42. In the update mode the factory's loader runs, and its lamp is its own.

## v2.6

**The buttons and settings of all MIKA and KITSUNE radios.** `core/input/keyassign.c` has the functions the keys come with,
`share_settings()` in `boards/rt4d/board.c` sets them and the shared settings once, on the first start.

| Key | Press | Hold |
|---|---|---|
| Side key 1, upper | Power | Spectrum |
| Side key 2, lower | Weather | Monitor |
| Orange, EXIT | Back; switch between A and B | Main screen |
| `*` | Scan | Lock the keys |
| `#` | Channels or VFO | Quick settings |
| 0 to 9 | Digit | FM broadcast, scan, A/B, channels or VFO, copy the channel to the VFO, weather, power, FM or DMR in the VFO, reverse, call back |

VOX, on 7 on the other radios, isn't possible: the microphone doesn't reach the processor.

**Weather radio** (`core/ui/ui_weather.c`): the seven NOAA channels. It opens on NOAA WX1 and stays there; OK or `*` looks for the strongest. Up, Down or 1 to
7 choose another one, `*` or the four squares look again. PTT transmits on the channel, not here.

**40 FM stations with names**, in flash at 0x330000 (`kstore_fm_load`, `boards/rt4d/kitsune_store.c`); the 20 of older versions are taken
over. Over the cable they are read with `52 4B 46 E3` and written as region `A7`. The keys are those of the other radios: Up and
Down 0.1 MHz or the next station of the list, held search; `*` searches up; `#` list or frequency; the four squares save or remove;
digits type a frequency; EXIT or 0 held leaves. "FM 0.1 steps" is gone: the search takes the odd tenths, tuning every tenth.

**The menu** has the groups and names of the other radios: Receiving, Transmitting, Screen, Buttons, Digital.

The settings block has three more: 39 `*` pressed, 40 `#` pressed, 41 `#` held (0: quick settings). Side keys and held digits are given as
the function they have, not as 0 for "as it came".

## v2.5

**Low, medium, high**, the same on every MIKA and KITSUNE radio: low 1 W, medium about half of high but 2.5 to 4.5 W, high all the radio
has. On FM all three, by shares of the factory's levels (`rt4d_cal_drive`, `boards/rt4d/cal_rt4d.c`):

| | Low | Medium | High |
|---|---|---|---|
| 2 m | 85 % of the factory's low | 67 % of its high | its high |
| 70 cm | 96 % of its low | 70 % of its high | its high |

These shares made 1 W and about half on the RT-752, which has the same transceiver. On an RT-4D they haven't been measured yet.

**DMR has low and high only.** There the DMR module keys the transmitter, and its command for the power (`17`) knows these two. A DMR
channel set to medium is on low, and shows it.

GMRS channels 8 to 14 (467.5625 to 467.7125 MHz) always go out narrow and with half a watt at most (FCC 95.1767).

In the codeplug a medium channel is a low one with `M` in its byte 31, so other programs and firmware see low. Setting 18 of the
settings block is 0 low, 1 high, 2 medium.

## v2.4

**All DMR users.** KITSUNE CPS gets RadioID.net's list, packs it and writes it to the radio; a call then shows the call sign, the
first name and the city with its state and country ("Fairview, OH US"). The factory's address book is text and holds about 268,000
lines in 12 MB. The packed list takes about 9 bytes a user, so 320,000 need under 3 MB: IDs as differences, call signs as numbers in
base 37, first names and places from tables with the most frequent first. `boards/rt4d/addressbook_rt4d.c` describes it.

It goes where the address book of REFW or of the factory's firmware was, at 0x400000, over the cable as region `A6` of the link.
Its first page is written last, so an interrupted transfer leaves no list rather than a wrong one. Without a new list the old
address book is still read. Radio Test, on its second page (`*`), says how many users there are.

## v2.3

**FM transmits.** Up to v2.2 the transceiver was keyed, but the amplifier behind it never was. The BK4819's own output pins,
register 0x33, switch this radio's front end, and neither this port nor KITSUNE had ever changed them from `0x0100`. How it was
found: an unmodified image of a firmware that is known to transmit was run in the project's emulator, and the registers it writes
and the pins it moves were recorded while PTT was pressed, on 13 frequencies from 125 to 900 MHz. Only that record was used.

| 0x33 | Below 240 MHz | Above |
|---|---|---|
| Receive | `0x0102` | `0x0110` |
| Transmit, once the carrier is up | `0x0104`, then `0x010C` | `0x0120`, then `0x0128` |
| After PTT | `0x0108`, `0x0100` | the same |

It also settled where the factory's level goes: register 0x36 is four times the level in the high byte (the amplifier's bias) and
`0xFF` in the low one. The receive filter of each band is switched too now, which KITSUNE never did either.

**FM broadcast radio** (`core/ui/ui_bcast.c`, `boards/rt4d/bcast_rt4d.c`), 87.5 to 108 MHz: hold 0, or the menu.

| Key | |
|---|---|
| Up / Down | One step (the odd tenths; every tenth with "FM 0.1 steps" on); held: search. Between the stored stations in MEM |
| Digits | The frequency in VFO, station 1 to 10 in MEM |
| `#` | VFO or MEM |
| Four squares | VFO: store, 20 places. MEM, held: remove |
| `*` | Search upwards |
| Exit, or 0 held | Back to the channels. PTT too, and it transmits on the channel |

Channels aren't heard while it plays. No RDS: the BK1080 in the RT-4D has none, and its sound doesn't reach the processor.

**The talkgroup follows the channel.** Changing the channel during a call took the call's talkgroup along, for as long as calls
went on. The call now ends with the channel. When a call on another talkgroup of the RX group list was heard, the last line says
for how long PTT answers it ("PTT:TG9 9s"); "Call hold time" 0 turns that off.

Both channels show their number in dual standby. 400 to 420 MHz is receive only: 70 cm is 420 to 480 MHz on every KITSUNE and
MIKA radio.

## v2.2

Radio Test: the DMR module's version is read right (its bytes are pairs of digits: 1.2.0.32 was shown as 1.2.0.50), the lines no
longer change back and forth in dual standby with an FM and a DMR channel, the FM levels show on every channel, and KITSUNE's own
version stands at the top.

## v2.1

FM high and low power. Up to v2.0 FM always transmitted at one fixed level, `0x008C` in the transceiver's register 0x36: a low
setting for the test bench ("PA level 3 of 15") that came with the RT-4D port and was never replaced. The factory firmware takes
the level from a table every radio gets at the factory, and so does KITSUNE now (`boards/rt4d/cal_rt4d.c`, only read, never
written):

| Where in the data flash | What |
|---|---|
| 0x0000, copy at 0x1000 | 4 KB, first byte 0x9A, 32 bytes of header, then 112 bytes a band |
| Band 0 from 135 MHz, band 1 from 400 MHz | At 0x10 of a band 16 levels for high power, at 0x20 16 for low power: 0 to 63, one every 5 MHz |

(v2.3 corrected how the level is written, see there.) With PTT released the register is 0. A radio without a sound
table keeps the old bench level; Radio Test on an FM channel shows the levels (low/high at 146 and at 446 MHz) or "no table".

The table's layout was found in the documentation of the GPL program rt4d-programmer (F4JCF, EA1NK); none of its code is used.

## v2.0

New screens (`core/ui/ui_screens.c`, `ui_spectrum.c`) in a typeface drawn for this panel, KITSUNE Block (`tools/blockfont.py`):
strokes two dots thick, 8x13 dots a letter, the main line at twice that.

| Before (v1.6) | Now |
|---|---|
| Menus in 5x8 letters | Four rows of 8x13. A row whose value doesn't fit beside its name takes two rows when it is chosen |
| Two channels: one large, the other small | The same size, each with a line of details. A tag marks where PTT talks; the one receiving or transmitting is white on black |
| One channel | Its name, then the frequency (the talkgroup on DMR) 20 dots high |
| DMR calls: small print | The caller's call sign or ID large, the name, the talkgroup |
| - | Spectrum: 64 steps of 5 to 100 kHz. Up/Down move the marker, `*` puts it on the strongest signal, `#` changes the step, the four squares tune to it. FM only: on DMR the module has the receiver |
| Diagnostics: raw numbers | Radio Test: signal, transceiver, DMR module and its version, damaged frames, battery |
| FM channels showed H or L | They don't: this driver has one FM transmit power. DMR has two |
| Key hints setting | Gone; there is no hint row |

`KEYFN_SPECTRUM` (23) can be put on a side key or a held digit.

## v1.6

| Before (v1.5) | Now |
|---|---|
| Reading and writing needed DOWN held while switching on | The radio only has to be on. The serial port listens on PA12 all the time; a program's first request (`52 00 00 52` or `34 00 00 10 44`) saves the settings and restarts the radio into the link. It goes back to normal when the program is done, or after 10 s of silence |
| Bytes from the cable, which shares its pin with PTT, could key the transmitter of a radio that was simply on (seen in the emulator) | PTT counts only when the line is low for 200 us without a break, which no byte is, and not within 40 ms of a whole byte |
| - | Key Define: holding 0-9 on Home starts a function |
| Scan mode, scan dwell and busy lock were fixed | Basic Set and Analog Set, and over the cable |

New numbers in the settings block: 25 dual standby, 26 scan mode, 27 scan dwell, 28 busy lock, 29-38 holding 0-9.

## v1.5

Keys, screen and menu follow the RT-4D's own printed manual again (`CONFIG_HOME_CLASSIC`). Only the public manual was used
for that, no code of another firmware.

| Before (v1.4) | Now |
|---|---|
| The four-squares key did nothing on a tap; held, it opened a "Mode" list without use on this radio | It is MENU and OK, on a tap |
| A key pressed while the light was off only switched the light on | It does its job too |
| Home had a layout of its own | Icons; zone or VFO MODE; the main channel large with its marker; the second line; channel, mode, tone, power, width |
| The other channel of dual watch only on a screen of its own | Under the main channel, in the same place. A second marker shows a call there |
| Menu: Contacts, Recent, Zones, Channels, Tools, Settings | Basic Set, Key Define, Analog Set, Digital Set, Channel Set, Zone Set, Contacts, Channel List, Last Calls, Scan; the digit opens a row |
| `#` did nothing in names and lists that ask for it | Works |
| Writing channels from the computer reset what the side keys do | Kept |
| No radio settings over the cable | All of them (below) |

| Key | Tap | Hold |
|---|---|---|
| Four squares | Menu, OK | Save the channel's changes |
| Green | OK; Home on a DMR channel: who to call | As above |
| Orange | Exit; Home: channel A / B | Home from anywhere |
| `*` | Home: name, frequency or number | Lock |
| `#` | Home: quick settings | VFO / channel |
| Side key 1, 2 | Monitor; FM / DMR in the VFO | -; VFO / channel |

### Settings over the PC link (v1.5)

Read block `52 4B 53`, write region `A5 00 00`: 1 KB, `KSET`, version 1, the count, two spare bytes, then four bytes a
setting: number, 0, value (signed, least significant byte first). `boards/rt4d/kitsune_set.c` has the numbers and ranges.
Unknown numbers and values out of range are passed over. Refused (`FF`) by a radio that hasn't started normally once.

## v1.4

A check of the whole firmware: every file read, a static analyzer, and faults set off on purpose in the emulator.

| Fault found in v1.3 | Now |
|---|---|
| After a crash while transmitting the transmitter stayed on until the restart was finished (about 0.4 s in the emulator) | Off within about 2 ms |
| A DMR module that died in the middle of a transmission was switched off, but the transceiver it had keyed was not: on the air until the radio was switched off | Stopped after about 1.4 s, when the module has failed to answer three times |
| Nothing noticed a radio task that waits for ever, which alone can end a transmission | The watchdog restarts the radio after about 15 s |
| After an FM transmission the receiver kept the transmitter's tone and power words, so a channel with an RX CTCSS or DCS tone could stay silent, or open for the wrong tone, until the channel was changed | The whole receive set-up is written again |
| A caller's name looked up while a setting was being saved could read garbage: two tasks on one memory bus | One at a time |
| Battery saver, auto power off, key tones, mic gain, VOX, messages, privacy, location, hotspot, roaming, APRS and other menu entries did nothing on this radio | Mic gain works on FM. The others are gone from the menus |
| "Default squelch" showed 5 while 3 was in use | Shows the one in use |

Also new: a monitor (quick menu 5, or the upper side key; on DMR it is the digital monitor), and Settings > Keys gives the
three side keys other functions. Removed: names of other firmware on the screens, the encryption key reader, the serial
debug link, the patches for the module's firmware, the unused self-updater and the board code of features that were never
connected. Settings and channels of v1.3 are kept.

## Changed from the RT-4D port

| Was | Now |
|---|---|
| Channels never loaded and settings were lost at power off; the storage map pointed at the copy of the calibration | Storage in a blank area of its own (0x280000-0x32FFFF). The flash driver refuses every write outside it |
| - | Copies channels, zones, contacts, group lists and DMR ID from a REFW beta 41+ codeplug at the first start |
| Receive and transmit frequency, timeslot and power read from the wrong fields | Corrected |
| Microphone off on every channel with CTCSS or DCS | On |
| PTT dead: its pin was given to the cable | PTT works, and the cable too |
| Speaker opened at every tune, squelch or not | Follows the squelch |
| RX CTCSS / DCS ignored | Checked |
| A VFO never opened its squelch in a build without P25 | Fixed |
| A crash at start-up restarted the radio for ever | Safe start after three in a row |
| 136-174, 400-480 MHz FM | Also receives 108-600 and 840-960 MHz; AM from 108 to 137 MHz |

## DMR in v1.3

v1.2 said it received DMR. It set the module up with the wrong fields and left its audio off the speaker, so it most likely
played nothing. v1.3 does DMR through the HF6853 module's own firmware, as the factory firmware does:

| Part | What it does |
|---|---|
| Transmit | Group, private and all calls, through repeaters and simplex, with the channel's timeslot, color code and Low or High power. A repeater that doesn't answer is asked twice, then the screen says so |
| Receive | Only what is on the channel: its receive group list, the talkgroup PTT goes to, and private calls to you. Checked by the module and again by the firmware. Signal level in dBm |
| Digital monitor | Every call on the channel's timeslot and color code (quick settings, 5) |
| Names | From the contacts, then from the factory address book in the memory chip (269,372 entries in the copy tested) |
| Reply | PTT within the reply window answers the last caller; choosing another target ends the window |
| VFO | FM or DMR (tap side key 2) |
| Transceiver hand-over | The BK4819 belongs to the module in DMR and to the processor in FM; the pins are released before the other side starts |
| Faults | A module that stops answering is power cycled. If it doesn't confirm the end of a transmission after three tries its power is cut. Without the module FM works as before |

The frame order comes from RadioFoundry's later RT-4D work by KC1WSO (MIT) and from watching what other firmware sends to the
module in an emulator. No code of a closed or GPL project was used. Code: `boards/rt4d/dmr_module_rt4d.c`,
`boards/rt4d/addressbook_rt4d.c`, `core/dmr/call/dmr_call_module.c`.

The first DMR channel after switching on takes about two seconds until the module has started.
