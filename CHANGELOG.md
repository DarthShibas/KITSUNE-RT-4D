# Changes: KITSUNE for the Radtel RT-4D

Newest first. What the current version does as a whole is on the [front page](README.md); what each version changed inside is in [source/HISTORY.md](source/HISTORY.md). Versions older than
v2.8 are described only there. The Mac program has its own list, in
[KITSUNE-Amateur-Radio-CPS](https://github.com/DarthShibas/KITSUNE-Amateur-Radio-CPS/blob/main/CHANGELOG.md).

## v2.29

- **A new spectrum, the same as on every MIKA and KITSUNE radio.** It shows one whole band at a time, and 2 and 5 change the band. Before, it showed 64 steps around the channel, silently
- **It scans the whole band by itself and stops at its end:** when you open it, in another band, and when Up or Down is held. A signal doesn't stop it on the way. The screen says SCAN
  and how far it is, and then how many peaks there are
- **Up and Down go from peak to peak** and play what is there, from the last one on to the first. If a peak has gone silent, it says HOLD and waits until it comes back
- **6 and 9 set how far above the noise a peak has to be,** from 0 to 40 dB, 3 dB each; held, they keep going. The dotted line moves at once
- 3 changes between FM and AM, 7 makes it silent, the menu button takes the peak along, EXIT leaves
- It opens on DMR channels too now, and has a band FM RADIO
- Tested in an emulator, not on a real radio yet

## v2.28

- **Contrast is 4 as standard,** instead of 8. On a real radio 8 still showed gray dots in the background, and 4 looks better
- A contrast you have chosen yourself stays. To change it: Menu, Screen, Contrast, 1 to 15. The screen changes while you press UP and DOWN; the menu button keeps it, EXIT leaves it as it was
- Nothing else changed

## v2.27

- **Lighter screen background:** the panel got too much voltage, so dots that should be off showed as gray. The new standard is lower
- **Contrast** is a setting now, 1 to 15: Menu, Screen, Contrast. The screen changes while you press UP and DOWN; the menu button keeps it, EXIT leaves it as it was. 8 is the standard,
  14 is how it was before. If gray dots still show, go lower; if the letters are pale, go higher
- KITSUNE CPS 2.80 has Contrast too: Settings, Screen
- The setting works on a real radio. There 8 still showed some gray dots, so v2.28 starts at 4

## v2.26

- **KITSUNE CPS can choose the zone the radio starts in:** Settings, Receiving, Zone. After Write radio it is on the first channel of that zone
- It works on a real radio, tried with the 200 channels of SHTF 200 as a zone

## v2.25

- The screen keeps A and B while it scans, and dual watch goes on afterwards
- Up and Down while scanning go on in that direction instead of stopping the scan
- The squelch works on AM. Before, noise in the air band opened it and held the scan

## v2.24

- Three fixed powers with nothing to set: Low 1 W, Medium half of High, High all the radio has. Medium on 70 cm is 1.8 W now instead
  of 2.9 W; measured afterwards, it is 1.88 W. GMRS channels 8 to 14 send next to nothing, because the amplifier can't make half a watt reliably

## v2.23

- More ranges for setting Low on Radio Test: D goes on to its end, E and F are new

## v2.22

- Two more ranges, C and D, for setting Low where the power jumps in the first two

## v2.21

- Finer steps for Low on 70 cm and GMRS, and a second range with EXIT, because one step could jump from 0.11 to 1.58 W.
  What was saved with v2.20 stays

## v2.20

- Low can be set with a watt meter for each radio, on its Radio Test page: hold PTT, Up or Down, and MENU saves it. Two radios gave
  0.86 and 2.9 W with the same setting
- GMRS channels 8 to 14 start with next to nothing until they are set that way, because a second radio gave 2 W there and half a
  watt is allowed
- The channel's number is under the A or B, so its name has the whole line

## v2.19

- When another firmware has left data where KITSUNE stores everything, the start asks whether to clear it: hold 1.
  Before, it said "Memory in use" for a moment and went on dark, with its built-in channels and without saving anything

## v2.18

- The weather radio opens on the first channel and stays there. OK or `*` looks for the strongest. The channels are
  called NOAA WX1 to NOAA WX7

## v2.17

- GMRS channels 8 to 14 transmit with half a watt. Nothing was measured there before; this setting measured 0.45 W on
  one radio

## v2.16

- One All Channels zone, always the first, with every channel, up to 1024. Before, there were several with 80
  channels each
- A zone of up to 200 channels stays one zone. Before, it was cut into "Name", "Name 2" and so on after every 80 channels

## v2.15

- Radio Test can try the power steps on GMRS channels 8 to 14 too, to find their half watt with a watt meter and a
  dummy load. Nothing has been measured there so far. The page shows the step while PTT is held

## v2.14

- Low on 70 cm is 1 W. It was 1.55 W; the new setting measured 1.08 W on one radio
- GMRS channels 8 to 14 are stronger, for a little under half a watt. With v2.13 nothing was measured there. The new setting
  isn't measured yet
- Radio Test has finer steps between nothing and 1 W on 70 cm

## v2.13

- A frequency you type is taken by itself, at once with all eight digits and after 2 seconds with five or
  more. Before, the screen showed it, but PTT still transmitted on the old frequency until MENU or `#` was pressed
- GMRS channels 8 to 14 have a new setting for half a watt. With v2.11 nothing was measured there. Not measured yet
- Radio Test can try 16 weaker powers on a watt meter: hold PTT there and press Up or Down

## v2.11

- Low is set for 1 W from more measurements: with v2.10 it was 0.28 W on 2 m and 1.48 W on 70 cm. GMRS channels
  8 to 14 transmit again; with v2.10 nothing went out there

## v2.10

- No more bright flash when the radio starts, or when a computer reads or writes
- Low is set again after a measurement, for about 1 W. On 2 m it was only 0.05 W
- FM broadcast shows the station's name in the top bar, and the screen says PC LINK while a computer reads or writes

## v2.9

- Transmits on 2 m. The radio's switch between the 2 m and the 70 cm amplifier was never set
- The FM broadcast radio works. Its chip had no power, so the screen said "FM chip: no answer"
- Low and Medium on 70 cm are set after a measurement, for about 1 and 2.5 W

## v2.8

- The FM squelch no longer stays open on empty channels. It uses the radio's own factory squelch table now
- Brightness works, and the light dims and goes off after the time in the settings. Before, it was always fully on
- The Shiba Inu is the start picture
