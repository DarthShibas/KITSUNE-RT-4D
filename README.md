<img src="images/icon.png" width="128" alt="KITSUNE">

# KITSUNE

Two things for Radtel radios:

- **KITSUNE v1.2**, firmware for the Radtel **RT-4D**
- **KITSUNE CPS 1.3**, a macOS program that edits channels, backs up and installs firmware on the **RT-4D** and the **RT-890**

Independent and unofficial: not made or endorsed by Radtel, RadioFoundry, REFW or M7OCM.

> **Tested in emulators only, not yet on a real radio or a real Mac.** Use at your own risk and make the full backup first.

## Download

| File | For |
|---|---|
| [KITSUNE-CPS-1.3.dmg](downloads/KITSUNE-CPS-1.3.dmg) | The Mac program. Contains both firmware files |
| [KITSUNE-CPS-1.3-mac.zip](downloads/KITSUNE-CPS-1.3-mac.zip) | The same, if the .dmg won't open |
| [KITSUNE_v1.2_RT-4D.bin](firmware/KITSUNE_v1.2_RT-4D.bin) | The RT-4D firmware alone |

On a file's page, use the download button at the top right. Checksums are in `SHA256SUMS`.
MIKA, the RT-890 firmware, has its own page: [mika-rt890](https://github.com/DarthShibas/mika-rt890).

## Install the Mac program

1. Open the .dmg and drag **KITSUNE CPS** onto **Applications**.
2. Open it. macOS stops it the first time, because it isn't signed with a paid Apple developer account: choose **Done**,
   open **System Settings > Privacy & Security**, and choose **Open Anyway**.
3. It opens in your usual browser. Everything stays on your Mac.
4. Choose your radio in the menu at the top left.

## Back up and install firmware

Open the **Firmware** tab. It has a full backup, the install button and the steps for the radio you chose.

| | RT-4D | RT-890 |
|---|---|---|
| Update mode | Hold PTT while switching on | Hold both side keys while switching on |
| Reading and writing channels | Hold DOWN while switching on (KITSUNE), or switch on normally (other firmware) | Switch on normally |

## What KITSUNE v1.2 can't do

It listens on DMR but can't transmit on it, and it has one, low, transmit level. If you talk on DMR every day, stay with
your current firmware for now. [source/KITSUNE.md](source/KITSUNE.md) lists all changes and limits.

Transmit only where you are licensed to.

## Build it yourself

- `source/build.sh` fetches RadioFoundry, applies `kitsune-1.2.patch` and builds the firmware. With clang 18 the result is
  the same file as the download, byte for byte.
- `cps/build.sh` makes the .dmg.
- To add a radio to the program, see [cps/radios/README.txt](cps/radios/README.txt).

## License

MIT. The firmware is based on [RadioFoundry](https://github.com/radiofoundry/radiofoundry): `LICENSE`, `AUTHORS` and
`CONTRIBUTORS` are theirs. The MIKA firmware inside the Mac program is under the Apache License 2.0; its license and notice
are in `cps/licenses/`.
