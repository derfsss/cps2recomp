# Pang! 3 Recomp

> Part of **[CPS-2 Recomp](../../README.md)**: one download and one launcher for every Capcom arcade game this
> project has ported. This page is about Pang! 3; the [main page](../../README.md) says how to download and
> play.

An unofficial native port of the arcade game *Pang! 3* (Mitchell, 1995, CPS-1 board), a puzzle shoot-'em-up: two
hunters who pop bouncing balloons with harpoons. Made by static recompilation.

> **Classic CPS-1 port, with sound.** The game's picture, controls, music and effects run on the toolkit's shared
> classic CPS-1 board (YM2151 and OKI MSM6295). The board's settings are declared in `game.cfg`; there are no
> features of the port's own yet.

**No game files are included.** You need your own copy of the game: the arcade ROM set `pang3` (Europe 950601), from
a board you own. This project cannot help you get one.

This project is not affiliated with, endorsed by, or sponsored by Mitchell or Capcom. *Pang! 3* is a trademark of
its owner.

## What you need

- The ROM set `pang3` (*Pang! 3 (Europe 950601)*): `pang3.zip` or a folder with its files (a merged zip works too:
  files are found by checksum). Other regions and revisions are refused.

## Building from source

With your own ROM set in `rom/pang3/` (ignored by Git), from the repository's top:

```sh
make GAME=pang3            # twice the first time
make GAME=pang3 explore    # once: finds the game's code by made-up play and translates it
make GAME=pang3 run
```

## Progress

**Where it stands.** It plays: in made-up play its picture is the same as the board's frame by frame (`--video
check`), and its translated code does the same as the interpreter, block by block (`make check-blocks`). Two
players; one button, Shot. The 68000 runs at 12 MHz.

What this game needed from the toolkit:

- **Its program partly enciphered.** The B-board's Mach215 deciphers the low byte of each word from 0x80000
  (`mach215` on the board line); the port deciphers the whole program as it loads it, as MAME does.
- **Its settings in an EEPROM.** The board has a 93C46 in place of DIP switches, at the CPS-B's register 0x7A; the
  port keeps what the game writes there in the game's saves folder (eeprom.bin).
- **Graphics files in two halves** (`name:crc>FIRST,SECOND.w`): each file's second half fills another of the 64-bit
  rows' words, as MAME's ROM_CONTINUE puts it.

**Next.** Features of its own.

## Reproducible checks

```sh
make GAME=pang3 check-blocks FRAMES=8000 ARGS="--auto 5:400:1"
```

The game's code is checked against the interpreter block by block over 8,000 frames of made-up play.
