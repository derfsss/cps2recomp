# Dynasty Wars Recomp

> Part of **[CPS-2 Recomp](../../README.md)**: one download and one launcher for every Capcom arcade game this
> project has ported. This page is about Dynasty Wars; the [main page](../../README.md) says how to download and
> play.

An unofficial native port of the arcade game *Dynasty Wars* (Capcom, 1989, CPS-1 board), a beat-'em-up on horseback:
four generals of the Three Kingdoms. Made by static recompilation.

> **Classic CPS-1 port, with sound.** The game's picture, controls, music and effects run on the toolkit's shared
> classic CPS-1 board (YM2151 and OKI MSM6295). The board's settings are declared in `game.cfg`; there are no
> features of the port's own yet.

**No game files are included.** You need your own copy of the game: the arcade ROM set `dynwar` (USA, B-Board
89624B-?), from a board you own. This project cannot help you get one.

This project is not affiliated with, endorsed by, or sponsored by Capcom. *Dynasty Wars* is a trademark of its
owner.

## What you need

- The ROM set `dynwar` (*Dynasty Wars (USA, B-Board 89624B-?)*): `dynwar.zip` or a folder with its files (a merged
  zip works too: files are found by checksum). Other regions and revisions are refused.

## Building from source

With your own ROM set in `rom/dynwar/` (ignored by Git), from the repository's top:

```sh
make GAME=dynwar            # twice the first time
make GAME=dynwar explore    # once: finds the game's code by made-up play and translates it
make GAME=dynwar run
```

## Progress

**Where it stands.** It plays: in made-up play its picture is the same as the board's frame by frame (`--video
check`), and its translated code does the same as the interpreter, block by block (`make check-blocks`). Two
players; two buttons: Attack left, Attack right. The 68000 runs at 10 MHz.

What this game needed from the toolkit:

- **Free play on switch A:8**, where this board has it.

**The Board page** (the in-game menu's, F1 or Esc, and the launcher's): the DIP switches by name, from game.cfg's
`board_option_N` lines: difficulty, continue, demo sound, each "As the board is set" unless chosen. The board reads
them only as it starts, so a change takes effect after Reset. Free play is the port's own switch, which sets the
board's.

**Next.** Features of its own.

## Reproducible checks

```sh
make GAME=dynwar check-blocks FRAMES=8000 ARGS="--auto 5:400:1 --features free_play"
```

The game's code is checked against the interpreter block by block over 8,000 frames of made-up play.
