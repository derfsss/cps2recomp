#!/bin/sh
# SPDX-License-Identifier: GPL-3.0-only
# A game's program for AmigaOS 4 (PowerPC, clib4), cross-compiled in a docker image.
#
#   OS4_IMAGE=IMAGE tools/amigaos4/build.sh GAME   (from the repository's top folder, with docker)
#
# IMAGE is any image with ppc-amigaos-gcc 15 on its PATH and the AmigaOS 4 SDK in /opt/ppc-amigaos/ppc-amigaos/SDK,
# with clib4, and SDL3 and zlib built for clib4 in the SDK's local/clib4 folder (tools/amigaos4/toolchain.cmake).
#
# The game's code is translated first on this machine, as for any build ('make GAME=... NO_APP=1', which needs the
# player's ROM set in rom/GAME/): its work/GAME/gen is then compiled for AmigaOS. Without it (no work/GAME/gen/native_*),
# the program runs everything in the interpreter. The program is written to build/amigaos4/GAME/GAME, and stripped
# beside it as GAME.stripped (the one to copy to the Amiga). Nothing of the
# game's (ROMs, translated code, the program) is ever committed or shipped by this script.
set -e
GAME=${1:?usage: tools/amigaos4/build.sh GAME}
IMAGE=${OS4_IMAGE:?set OS4_IMAGE to the docker image with the AmigaOS 4 cross-compiler (see the top of this file)}
[ -d "games/$GAME" ] || { echo "no games/$GAME" >&2; exit 1; }
[ -f "work/$GAME/gen/game_info.h" ] || { echo "no work/$GAME/gen: run 'make GAME=$GAME NO_APP=1' first" >&2; exit 1; }
# (the folder as docker names it: on Windows, from Git Bash, C:/...)
SRC=$(pwd -W 2>/dev/null || pwd)
MSYS_NO_PATHCONV=1 docker run --rm -v "$SRC:/src" -w /src "$IMAGE" sh -c "
  set -e
  # (SDL3's CMake files name /SDK/local/clib4, its place on AmigaOS)
  ln -sfn /opt/ppc-amigaos/ppc-amigaos/SDK /SDK
  cmake -S . -B build/amigaos4/$GAME -G Ninja -DCMAKE_TOOLCHAIN_FILE=tools/amigaos4/toolchain.cmake \
    -DCMAKE_BUILD_TYPE=Release -DGAME=$GAME -DGAME_DIR=/src/games/$GAME -DWORK_DIR=/src/work/$GAME \
    -DRECOMP_ARCHIVE_RAR=OFF > /dev/null
  ninja -C build/amigaos4/$GAME $GAME
  ppc-amigaos-strip -o build/amigaos4/$GAME/$GAME.stripped build/amigaos4/$GAME/$GAME
  # (only this game's folder: going through every game's on a shared folder takes minutes)
  chown -R $(id -u):$(id -g) build/amigaos4/$GAME
"
ls -l "build/amigaos4/$GAME/$GAME.stripped"
