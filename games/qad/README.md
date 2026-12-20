# Quiz & Dragons Recomp

> Part of **[CPS-2 Recomp](../../README.md)**: one download and one launcher for every Capcom arcade game this
> project has ported. This page is about Quiz & Dragons; the [main page](../../README.md) says how to download and
> play.

An unofficial native port of the arcade game *Quiz & Dragons* (Capcom, 1992, CPS-1 board), a quiz game: a fantasy
quest where each fight is a quiz question, answered with four buttons. Made by static recompilation.

> **Classic CPS-1 port, with sound.** The game's picture, controls, music and effects run on the toolkit's shared
> classic CPS-1 board (YM2151 and OKI MSM6295). The board's settings are declared in `game.cfg`; there are no
> features of the port's own yet.

**No game files are included.** You need your own copy of the game: the arcade ROM set `qad` (USA 920701), from a
board you own. This project cannot help you get one.

This project is not affiliated with, endorsed by, or sponsored by Capcom. *Quiz & Dragons* is a trademark of its
owner.

## What you need

- The ROM set `qad` (*Quiz & Dragons: Capcom Quiz Game (USA 920701)*): `qad.zip` or a folder with its files (a
  merged zip works too: files are found by checksum). Other regions and revisions are refused.

## Building from source

With your own ROM set in `rom/qad/` (ignored by Git), from the repository's top:

```sh
make GAME=qad            # twice the first time
make GAME=qad explore    # once: finds the game's code by made-up play and translates it
make GAME=qad run
```

## Progress

**Where it stands.** It plays: in made-up play its picture is the same as the board's frame by frame (`--video
check`), and its translated code does the same as the interpreter, block by block (`make check-blocks`). Two
players; four buttons: Answer 1, Answer 2, Answer 3, Answer 4. The 68000 runs at 12 MHz.

What this game needed from the toolkit:

- **Four answer buttons** (`button4` on the board line): the fourth is read at the player input's top bit.
- **No priority masks.** This board's CPS-B-12 has none (`FF` in cps_b), so no scroll layer's pixels are drawn over
  the objects.

**The Board page** (the in-game menu's, F1 or Esc, and the launcher's): the DIP switches by name, from game.cfg's
`board_option_N` lines: difficulty, wisdom, lives, continue, demo sound, each "As the board is set" unless chosen.
The board reads them only as it starts, so a change takes effect after Reset. Free play is the port's own switch,
which sets the board's.

**Next.** Features of its own.

## Reproducible checks

```sh
make GAME=qad check-blocks FRAMES=8000 ARGS="--auto 5:400:1 --features free_play"
```

The game's code is checked against the interpreter block by block over 8,000 frames of made-up play.
