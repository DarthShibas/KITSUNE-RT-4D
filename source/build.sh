#!/bin/bash
# Rebuilds KITSUNE_v1.2_RT-4D.bin. Needs git, make, python3, clang, lld and llvm (18 gives the same bytes as the release).
set -e
H="$(cd "$(dirname "$0")" && pwd)"; T="$H/tools-kitsune"; W="${1:-$H/build}"; FROM="${2:-https://github.com/radiofoundry/radiofoundry}"
B=723cfc0458afc07489795e0f2bcdb86628ecd626
if [ ! -d "$W" ]; then git clone "$FROM" "$W"; git -C "$W" cat-file -e $B 2>/dev/null || git -C "$W" fetch origin pull/1848/head; git -C "$W" checkout -q $B; git -C "$W" submodule update --init --recursive; git -C "$W" apply --binary "$H/kitsune-1.2.patch"; fi
mkdir -p "$T/lib"; "$T/bin/clang-cm4" -mcpu=cortex-m4 -mthumb -mfpu=fpv4-sp-d16 -mfloat-abi=hard -Oz -ffunction-sections -fdata-sections -c "$T/mini.c" -o "$T/lib/mini.o"
rm -f "$T/lib/libmini.a"; llvm-ar rcs "$T/lib/libmini.a" "$T/lib/mini.o"
# The version stamp of the release, so that the file comes out the same (leave these three out for a build of your own)
make -C "$W" RFOUNDRY_VERSION=46965aa7-dirty RFOUNDRY_GIT_TIME=1798135200 GITDIRTY=-dirty BOARD=rt4d CC="$T/bin/clang-cm4" OBJCOPY=llvm-objcopy SIZE=llvm-size -j4 CONFIG_P25=n CONFIG_NXDN=n BOARD_P25_VOICE_LEND=n CONFIG_CHANNEL_LIST=y CONFIG_CONTACT_EDIT=y CONFIG_KEY_ASSIGN=y CONFIG_DMR_TALKER_ALIAS=y
sha256sum "$W/build/rt4d/rfoundry_rt4d.bin"
