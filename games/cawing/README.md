# Carrier Air Wing Recomp

> Part of **[CPS-2 Recomp](../../README.md)**: one download and one launcher for every Capcom arcade game this
> project has ported. This page is about Carrier Air Wing; the [main page](../../README.md) says how to download and
> play.

An unofficial native port of the arcade game *Carrier Air Wing* (Capcom, 1990, CPS-1 board), a shoot-'em-up: three
jet fighters, each with its own weapons. Made by static recompilation.

> **Classic CPS-1 port, with sound.** The game's picture, controls, music and effects run on the toolkit's shared
> classic CPS-1 board (YM2151 and OKI MSM6295). The board's settings are declared in `game.cfg`; there are no
> features of the port's own yet.

**No game files are included.** You need your own copy of the game: the arcade ROM set `cawing` (World 901012), from
a board you own. This project cannot help you get one.

This project is not affiliated with, endorsed by, or sponsored by Capcom. *Carrier Air Wing* is a trademark of its
owner.

## What you need

- The ROM set `cawing` (*Carrier Air Wing (World 901012)*): `cawing.zip` or a folder with its files (a merged zip
  works too: files are found by checksum). Other regions and revisions are refused.

## Building from source

With your own ROM set in `rom/cawing/` (ignored by Git), from the repository's top:

```sh
make GAME=cawing            # twice the first time
make GAME=cawing explore    # once: finds the game's code by made-up play and translates it
make GAME=cawing run
```

## Progress

**Where it stands.** It plays: in made-up play its picture is the same as the board's frame by frame (`--video
check`), and its translated code does the same as the interpreter, block by block (`make check-blocks`). Two
players; two buttons: Shot, Bomb. The 68000 runs at 10 MHz.

What this game needed from the toolkit:

- **The chip's ID at register 0x00.** The game checks its CPS-B-16's ID as it starts, at the chip's first register,
  which game.cfg can now say.

**The Board page** (the in-game menu's, F1 or Esc, and the launcher's): the DIP switches by name, from game.cfg's
`board_option_N` lines: enemies' strength, player's strength, continue, demo sound, each "As the board is set"
unless chosen. The board reads them only as it starts, so a change takes effect after Reset. Free play is the port's
own switch, which sets the board's.

**Next.** Features of its own.

## Reproducible checks

```sh
make GAME=cawing check-blocks FRAMES=8000 ARGS="--auto 5:400:1 --features free_play"
```

The game's code is checked against the interpreter block by block over 8,000 frames of made-up play.
