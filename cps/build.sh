#!/bin/bash
# Puts the Mac app together and makes KITSUNE-CPS.dmg. Needs Python 3 only; runs on Linux and macOS.
set -e
cd "$(dirname "$0")"; rm -rf build; A="build/dmg/KITSUNE CPS.app/Contents"; mkdir -p "$A/MacOS" "$A/Resources"
cp Info.plist "$A/"; printf 'APPL????' > "$A/PkgInfo"; cp kitsune-cps "$A/MacOS/"; chmod 755 "$A/MacOS/kitsune-cps"
cp -R index.html server.pl AppIcon.icns rules.txt bands.txt channels.txt zips.txt weather.txt radios firmware licenses/* ../source/KITSUNE.md "$A/Resources/"
cp "Read me first.txt" build/dmg/; ln -s /Applications build/dmg/Applications
python3 build_dmg.py build/dmg build/KITSUNE-CPS.dmg "KITSUNE CPS"
echo "Made cps/build/KITSUNE-CPS.dmg"
