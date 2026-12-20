# Forgotten Worlds Recomp

> Part of **[CPS-2 Recomp](../../README.md)**: one download and one launcher for every Capcom arcade game this
> project has ported. This page is about Forgotten Worlds; the [main page](../../README.md) says how to download and
> play.

An unofficial native port of the arcade game *Forgotten Worlds* (Capcom, 1988, CPS-1 board), a shoot-'em-up: two
flying soldiers who turn to aim, with a shop between stages. Made by static recompilation.

> **Classic CPS-1 port, with sound.** The game's picture, controls, music and effects run on the toolkit's shared
> classic CPS-1 board (YM2151 and OKI MSM6295). The board's settings are declared in `game.cfg`; there are no
> features of the port's own yet.

**No game files are included.** You need your own copy of the game: the arcade ROM set `forgottn` (World, newer),
from a board you own. This project cannot help you get one.

This project is not affiliated with, endorsed by, or sponsored by Capcom. *Forgotten Worlds* is a trademark of its
owner.

## What you need

- The ROM set `forgottn` (*Forgotten Worlds (World, newer)*): `forgottn.zip` or a folder with its files (a merged
  zip works too: files are found by checksum). Other regions and revisions are refused.

## Building from source

With your own ROM set in `rom/forgottn/` (ignored by Git), from the repository's top:

```sh
make GAME=forgottn            # twice the first time
make GAME=forgottn explore    # once: finds the game's code by made-up play and translates it
make GAME=forgottn run
```

## Progress

**Where it stands.** It plays: in made-up play its picture is the same as the board's frame by frame (`--video
check`), and its translated code does the same as the interpreter, block by block (`make check-blocks`). Two
players; three buttons: Fire, Turn left, Turn right. The 68000 runs at 10 MHz.

What this game needed from the toolkit:

- **The dials.** The board's NEC uPD4701 counts each player's dial, which turns the soldier's aim (`dial` on the
  board line): buttons 2 and 3 turn it left and right.
- **The starfield**, as Strider's, its stars where this set keeps them (`stars=30,30@200000`).
- **Graphics files placed one by one** (`name:crc>OFFSET.w`), as this set's files are not in whole groups.

**The Board page** (the in-game menu's, F1 or Esc, and the launcher's): the DIP switches by name, from game.cfg's
`board_option_N` lines: difficulty, demo sound, each "As the board is set" unless chosen. The board reads them only
as it starts, so a change takes effect after Reset.

**Next.** Features of its own.

## Reproducible checks

```sh
make GAME=forgottn check-blocks FRAMES=8000 ARGS="--auto 5:400:1"
```

The game's code is checked against the interpreter block by block over 8,000 frames of made-up play.
