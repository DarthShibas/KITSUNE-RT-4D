<!-- SPDX-License-Identifier: MIT -->
# KITSUNE v1.2 for the Radtel RT-4D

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

## Not done

DMR is receive only and unproven on air. One transmit level, the port's low bench setting. No P25 or NXDN, no SSB, no
broadcast FM, no DMR texting.

## Keys at power on

PTT: the factory loader's update mode. DOWN: PC link. UP: copy the channels again.

## Build

```
make BOARD=rt4d CONFIG_P25=n CONFIG_NXDN=n BOARD_P25_VOICE_LEND=n CONFIG_CHANNEL_LIST=y CONFIG_CONTACT_EDIT=y \
	CONFIG_KEY_ASSIGN=y CONFIG_DMR_TALKER_ALIAS=y
```

v1.2 was built with clang 18 (`-Oz`) and a small C library of its own (`tools-kitsune/` in the source package).
