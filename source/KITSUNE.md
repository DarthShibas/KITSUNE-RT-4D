<!-- SPDX-License-Identifier: MIT -->
# KITSUNE v1.3 for the Radtel RT-4D

Based on [RadioFoundry](https://github.com/radiofoundry/radiofoundry), MIT licensed (branch of pull request 1848, the
RT-4D port by KC1WSO, commit 723cfc04). KITSUNE is an independent build, not a RadioFoundry release. No code from REFW,
from Radtel's firmware or from any GPL project is in it. `LICENSE`, `AUTHORS` and `CONTRIBUTORS` are RadioFoundry's.

**Tested in an emulator only, not yet on a radio.**

## Changed from the RT-4D port

| Was | Now |
|---|---|
| Channels never loaded and settings were lost at power off; the storage map pointed at the copy of the calibration | Storage in a blank area of its own (0x280000-0x32FFFF). The flash driver refuses every write outside it |
| - | Copies channels, zones, contacts, group lists and DMR ID from a REFW beta 41+ codeplug at the first start |
| Receive and transmit frequency, timeslot and power read from the wrong fields | Corrected |
| Microphone off on every channel with CTCSS or DCS | On |
| PTT dead: its pin was given to the cable | PTT works; the cable has its own start-up mode (hold DOWN) |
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
| Digital monitor | Every call on the channel's timeslot and color code (quick menu, 5) |
| Names | From the contacts, then from the factory address book in the memory chip (269,372 entries in the copy tested) |
| Reply | PTT within the reply window answers the last caller; choosing another target ends the window |
| VFO | FM or DMR (side key below PTT) |
| Transceiver hand-over | The BK4819 belongs to the module in DMR and to the processor in FM; the pins are released before the other side starts |
| Faults | A module that stops answering is power cycled. If it doesn't confirm the end of a transmission after three tries its power is cut. Without the module FM works as before |

The frame order comes from RadioFoundry's later RT-4D work by KC1WSO (MIT) and from watching what other firmware sends to the
module in an emulator. No code of a closed or GPL project was used. Code: `boards/rt4d/dmr_module_rt4d.c`,
`boards/rt4d/addressbook_rt4d.c`, `core/dmr/call/dmr_call_module.c`.

The first DMR channel after switching on takes about two seconds until the module has started.

## Not done

DMR is unproven on air. FM has one transmit level, the port's low bench setting. No encrypted DMR: a channel with a key in
the codeplug stays receive only, so it can't go out in the clear by mistake. No DMR texting, talker alias or roaming, no
beeps, no P25 or NXDN, no SSB, no broadcast FM.

## Keys at power on

PTT: the factory loader's update mode. DOWN: PC link. UP: copy the channels again.

## Build

```
make BOARD=rt4d CONFIG_P25=n CONFIG_NXDN=n BOARD_P25_VOICE_LEND=n CONFIG_CHANNEL_LIST=y CONFIG_CONTACT_EDIT=y \
	CONFIG_KEY_ASSIGN=y CONFIG_VFO_DMR=y
```

v1.3 was built with clang 18 (`-Oz`) and a small C library of its own (`tools-kitsune/` in the source package).
