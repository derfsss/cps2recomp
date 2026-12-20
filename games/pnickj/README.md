# Pnickies Recomp

> Part of **[CPS-2 Recomp](../../README.md)**: one download and one launcher for every Capcom arcade game this
> project has ported. This page is about Pnickies; the [main page](../../README.md) says how to download and
> play.

An unofficial native port of the arcade game *Pnickies* (Capcom, 1994, CPS-1 board), a falling-block puzzle game:
pairs of coloured blobs to turn and stack, after Compile's design. Made by static recompilation.

> **Classic CPS-1 port, with sound.** The game's picture, controls, music and effects run on the toolkit's shared
> classic CPS-1 board (YM2151 and OKI MSM6295). The board's settings are declared in `game.cfg`; there are no
> features of the port's own yet.

**No game files are included.** You need your own copy of the game: the arcade ROM set `pnickj` (Japan 940608), from
a board you own. This project cannot help you get one.

This project is not affiliated with, endorsed by, or sponsored by Capcom. *Pnickies* is a trademark of its owner.

## What you need

- The ROM set `pnickj` (*Pnickies (Japan 940608)*): `pnickj.zip` or a folder with its files (a merged zip works too:
  files are found by checksum). Other regions and revisions are refused.

## Building from source

With your own ROM set in `rom/pnickj/` (ignored by Git), from the repository's top:

```sh
make GAME=pnickj            # twice the first time
make GAME=pnickj explore    # once: finds the game's code by made-up play and translates it
make GAME=pnickj run
```

## Progress

**Where it stands.** It plays: in made-up play its picture is the same as the board's frame by frame (`--video
check`), and its translated code does the same as the interpreter, block by block (`make check-blocks`). Two
players; two buttons: Turn, Turn back. The 68000 runs at 12 MHz.

What this game needed from the toolkit:

- **The CPS-B-21's multiplier**, at the registers this board puts it (`mult=00,02,04,06`).
- **No free play.** The game has no setting for it, so the port offers none.

**The Board page** (the in-game menu's, F1 or Esc, and the launcher's): the DIP switches by name, from game.cfg's
`board_option_N` lines: difficulty, versus match, demo sound, each "As the board is set" unless chosen. The board
reads them only as it starts, so a change takes effect after Reset.

**Next.** Features of its own.

## Reproducible checks

```sh
make GAME=pnickj check-blocks FRAMES=8000 ARGS="--auto 5:400:1"
```

The game's code is checked against the interpreter block by block over 8,000 frames of made-up play.
