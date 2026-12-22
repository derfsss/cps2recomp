#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Tommy McLeroy. Part of cps2recomp.
"""Reads games/<id>/game.cfg (key = value lines, # comments).

  gamecfg.py KEY [GAME]            print one value
  gamecfg.py --header OUT [GAME]   write a C header with every value as a GAME_<KEY> string macro
  gamecfg.py --patched-at GAME     the instructions the game's patched sets (games/<id>/patched/*.cfg) change
  gamecfg.py --collection OUT GAME...   write the collection launcher's table of games (launcher/src/games.h)
"""

import os
import re
import sys

# Where games/ is: where this is run from (make runs it from the top, the example from example/), or else this repository
ROOT = os.getcwd() if os.path.isdir("games") else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(game=None):
    return read(os.path.join(ROOT, "games", game or os.environ.get("GAME", "vampire_savior"), "game.cfg"))


def read(path):
    cfg = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key, value = key.strip(), value.strip()
            # (a key given again adds to it: other_set, a line a set)
            cfg[key] = cfg[key] + " || " + value if key in cfg else value
    return cfg


def older_release(name):
    """Whether a patched set's config file is one of its set's older releases, kept so that a set made with that kit still
    plays when the kit's page offers only the latest (games/<id>/patched/<set>-rc5.cfg beside <set>.cfg)"""
    return "-" in os.path.basename(name)


def patched_files(folder):
    """A game's patched sets' configs, each set's latest release first and then its older ones, newest first"""
    def order(name):
        stem = name[:-len(".cfg")]
        number = re.search(r"-rc(\d+)$", stem)
        return (stem.split("-")[0], 1 if older_release(name) else 0, -int(number.group(1)) if number else 0, stem)
    names = [name for name in os.listdir(folder) if name.endswith(".cfg")] if os.path.isdir(folder) else []
    return [os.path.join(folder, name) for name in sorted(names, key=order)]


def patched(game):
    """The game's patched sets (games/<id>/patched/*.cfg: community patches of its own set, which its program plays
    too, docs/TOOLKIT.md), each with the lists of files it does not change taken from the game's. A set's older
    releases (older_release) come after it, with its name: the program takes the one whose files are there."""
    folder = os.path.join(ROOT, "games", game, "patched")
    cfg = load(game)
    sets = []
    for path in patched_files(folder):
        one = read(path)
        one["older_release"] = older_release(path)
        own = {key: one.get(key, "") for key in ("graphics", "sound_program", "samples", "board")}
        sets.append((dict(cfg, other_set="", **one), own))
    return sets


def played_by(game):
    """The other ports' games the game's program plays (their game.cfg's played_by names it), in the order of their ids"""
    games_dir = os.path.join(ROOT, "games")
    return [g for g in sorted(os.listdir(games_dir)) if os.path.exists(os.path.join(games_dir, g, "game.cfg"))
            and read(os.path.join(games_dir, g, "game.cfg")).get("played_by", "") == game]


def has_own_sources(game):
    folder = os.path.join(ROOT, "games", game, "src")
    return os.path.isdir(folder) and any(name.endswith(".cpp") for name in os.listdir(folder))


def versions(game):
    """The other revisions of its program the game's program plays: those of played_by with no sources of their own (the
    translator looks for their code in the game's program; each is a set in the game's Region list)"""
    return [g for g in played_by(game) if not has_own_sources(g)]


def parts(game):
    """The games of played_by with sources of their own, on the game's own set: each one's sources and the files that take
    its headers are compiled into the game's program too, as a part of their own (CMakeLists.txt's game parts), which
    --game ID starts; the translated code is the game's, with their hooks too (tools/recomp.py --other-hooks)"""
    found = [g for g in played_by(game) if has_own_sources(g)]
    for g in found:
        if load(g).get("rom_set") != load(game).get("rom_set"):
            sys.exit("games/%s/game.cfg: played_by = %s, with sources of its own, and another set (%s): the program's "
                     "translated code is of %s" % (g, game, load(g).get("rom_set"), load(game).get("rom_set")))
    return found


# A version's keys that the program reads for the set played (runtime/game_values.h), and those the game's own values are
# kept for whatever the version has (what the player reads in the launcher, and its files: other_sets)
VERSION_VALUE_KEYS = re.compile(r"^(video_writes|video_palette_commit|gfx_map|cpu_clock|dip|cps_b|region_at|online_words|"
                                r"score_table|score_high|board_free_play|board_option_\d+|cheat_\d+)$")
VERSION_OWN_KEYS = re.compile(r"^(id|name|title|app_id|rom_name|rom_set|program|graphics|sound_program|samples|key|rom_parent|"
                              r"board|played_by|version_of|sources|added|cover|logo|side_art_\d+|series|year|genre|description)$")


def version_values(game):
    """The values each version the game plays has of its own: (set, key, value) ("": none), in the order of their ids"""
    own = load(game)
    values = []
    for version in versions(game):
        cfg = load(version)
        # (the program runs the game's own sources, at the game's places: a revision whose places differ, or which is
        # made from other sources, would have hooks at the wrong instructions)
        if cfg.get("sources", game) not in (game, own.get("sources", "")):
            sys.exit("games/%s/game.cfg: played_by = %s, and its sources are %s's: the program has %s's"
                     % (version, game, cfg["sources"], game))
        family = os.path.join(ROOT, "games", version, "family.h")
        if os.path.exists(family):
            text = open(family).read()
            if "places: begin" in text and "places: end" in text:
                text = text.split("places: begin", 1)[1].split("places: end", 1)[0]
                moved = [(a, b) for a, b in re.findall(r"\{\s*0x([0-9A-Fa-f]+),\s*0x([0-9A-Fa-f]+)\s*\}", text)
                         if int(a, 16) != int(b, 16)]
                if moved:
                    sys.exit("games/%s/family.h: %d of the places its sources name are elsewhere than in %s (0x%s there, "
                             "0x%s here): the program has %s's hooks at its own places (played_by)"
                             % (version, len(moved), game, moved[0][0], moved[0][1], game))
        for key in sorted(set(own) | set(cfg)):
            if own.get(key, "") == cfg.get(key, "") or VERSION_OWN_KEYS.match(key):
                continue
            if not VERSION_VALUE_KEYS.match(key):
                sys.exit("games/%s/game.cfg: %s differs from %s's, and the program cannot take another revision's %s yet "
                         "(played_by)" % (version, key, game, key))
            if key == "region_at" and "region_at" not in own:
                sys.exit("games/%s/game.cfg: region_at, and %s has none (played_by)" % (version, game))
            values.append((cfg["rom_set"], key, cfg.get(key, "")))
    return values


def files_of(value):
    """A list of files by their checksums only (another set with the same files by other names has the same list)"""
    return sorted(part.split(":")[-1] for part in value.split())


def other_sets(game, with_patched=True):
    """other_set as the game's program is told it: the other regions' sets, the other revisions it plays (versions), then
    the patched ones (RomList::Other; with_patched False: not those, as the collection's launcher has them, each a row)"""
    cfg = load(game)
    lines = [cfg.get("other_set", "")]
    for version in versions(game):
        # (as a patched set: its program, and its graphics, sound and samples where they are not the game's)
        one = load(version)
        own = [one.get(key, "") if files_of(one.get(key, "")) != files_of(cfg.get(key, "")) else ""
               for key in ("graphics", "sound_program", "samples")]
        # (... and its program's pairs, where its board joins other chips than the game's: RomList::Other::pairs)
        pairs = re.search(r"\bpairs=(\d+)", one.get("board", ""))
        mine = re.search(r"\bpairs=(\d+)", cfg.get("board", ""))
        board = [] if (pairs and pairs.group(1)) == (mine and mine.group(1)) else ["pairs=%s" % (pairs.group(1) if pairs else 0)]
        lines.append(" | ".join([one["rom_set"], one["rom_name"], one["program"], one.get("key", "")] + own + board))
    for one, own in patched(game) if with_patched else ():
        lines.append(" | ".join([one["rom_set"], one["rom_name"], one["program"], one["key"], own["graphics"], own["sound_program"],
                                 own["samples"]] + ([own["board"]] if own["board"] else [])))
    return " || ".join(line for line in lines if line)


# What the collection's launcher is told of each game (launcher/src/description.cpp, GameInfo), in its order
COLLECTION_KEYS = ["id", "name", "rom_set", "rom_parent", "rom_name", "program", "graphics", "sound_program", "samples", "key", "display",
                   "players", "buttons", "board", "cps_b", "extra_set", "multi", "other_set", "series", "guests",
                   "mod_of", "genre", "released", "exe", "mod_author", "mod_url", "version_of", "cover", "added", "played_by", "logo"]


def quoted(value):
    return '"%s"' % value.replace("\\", "\\\\").replace('"', '\\"')


def write_if_changed(path, content):
    if not os.path.exists(path) or open(path).read() != content:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w") as f:
            f.write(content)


def main():
    args = sys.argv[1:]
    if len(args) >= 2 and args[0] == "--collection":
        lines = ["// Generated from games/*/game.cfg by tools/gamecfg.py --collection", "#pragma once", "",
                 "static const GameInfo kGames[] = {"]
        # (in the order of their names, as the player reads them; a series' games together, where its name is)
        def order(g):
            cfg = load(g)
            return (cfg.get("series") or cfg.get("name", g), cfg.get("name", g))
        rows = []
        for game in sorted(args[2:], key=order):
            cfg = load(game)
            cfg.setdefault("id", game)
            # (its Region list: the other regions' sets and the other revisions its program plays)
            # (a game played by another's program, with sources of its own: its row, under that game's, and that program)
            exe = cfg.get("played_by") or game
            rows.append(dict(cfg, exe=exe, other_set=other_sets(game, False)))
            # (its patched sets, each a mod's row with its own settings, played by the game's own program; a version's are in
            # the tile of the game it is a version of, as the version is)
            rows += [dict(one, id=one["rom_set"], exe=game, mod_of=cfg.get("version_of") or game, version_of="", multi="")
                     for one, _ in patched(game)]
        for cfg in rows:
            game = cfg["id"]
            # (a mod's game, or another version's, is one of the collection's, and in the same series: its row is under that game's)
            for key in ("mod_of", "version_of"):
                if cfg.get(key) and (cfg[key] not in args[2:] or load(cfg[key]).get("series") != cfg.get("series")):
                    sys.exit("games/%s/game.cfg: %s = %s is not a game of the collection in its series" % (game, key, cfg[key]))
            if cfg.get("mod_of") and cfg.get("version_of"):
                sys.exit("games/%s/game.cfg: mod_of and version_of: one or the other" % game)
            lines.append("    {" + ", ".join(quoted(cfg.get(key, "")) for key in COLLECTION_KEYS) + "},")
        lines.append("};")
        write_if_changed(args[1], "\n".join(lines) + "\n")
        return
    if len(args) >= 2 and args[0] == "--header":
        cfg = load(args[2] if len(args) > 2 else None)
        others = other_sets(args[2] if len(args) > 2 else os.environ.get("GAME", "vampire_savior"))
        if others:
            cfg["other_set"] = others
        patches = patched(args[2] if len(args) > 2 else os.environ.get("GAME", "vampire_savior"))
        lines = ["// Generated from game.cfg by cps2recomp/tools/gamecfg.py", "#pragma once", ""]
        for key, value in cfg.items():
            lines.append('#define GAME_%s "%s"' % (key.upper(), value.replace("\\", "\\\\").replace('"', '\\"')))
        # (the games compiled into its program as parts of their own, which --game ID starts: each one's main, renamed in
        # its part, CMakeLists.txt)
        own_parts = parts(args[2] if len(args) > 2 else os.environ.get("GAME", "vampire_savior"))
        if own_parts:
            lines.append("#define GAME_PART_MAINS " + " ".join('extern "C" int %s__cps2recomp_game_main(int, char **);' % g
                                                               for g in own_parts))
            lines.append("#define GAME_PARTS {" + ", ".join("{%s, %s__cps2recomp_game_main}" % (quoted(g), g) for g in own_parts) + "}")
        # (the values of the other revisions it plays that are their own: runtime/game_values.h)
        own_values = version_values(args[2] if len(args) > 2 else os.environ.get("GAME", "vampire_savior"))
        if own_values:
            lines.append("#define GAME_VERSION_VALUES {" + ", ".join("{%s, %s, %s}" % tuple(quoted(v) for v in one)
                                                                    for one in own_values) + "}")
        if patches:
            lines.append("#define GAME_PATCHED_NAMES {" + ", ".join("{%s, %s}" % (quoted(one["rom_set"]), quoted(one["name"]))
                                                                    for one, _ in patches) + "}")
        # (and the side art's keys together, a "key = value" line each: port/side_art.h reads them at run time)
        art = "".join("%s = %s\n" % (key, value) for key, value in cfg.items() if key.startswith("side_art"))
        if art:
            lines.append('#define GAME_SIDE_ART_LINES %s' % quoted(art).replace("\n", "\\n"))
        # (the games whose boards it runs beside its own, runtime/guest.h: each one's set as its own game.cfg has it)
        if cfg.get("guests"):
            entries = []
            for guest in cfg["guests"].split():
                g = load(guest)
                entries.append("{" + ", ".join(quoted(v) for v in (guest, g.get("rom_name", g.get("name", guest)), g.get("rom_set", ""),
                                                                    g.get("program", ""), g.get("graphics", ""), g.get("sound_program", ""),
                                                                    g.get("samples", ""), g.get("key", ""), g.get("rom_parent", ""),
                                                                    g.get("board", ""), g.get("cps_b", ""), g.get("gfx_map", ""),
                                                                    g.get("dip", ""), g.get("cpu_clock", ""))) + "}")
            lines.append("#define GAME_GUEST_TABLE {" + ", ".join(entries) + "}")
            # (each guest's instructions that write the video's registers, for its board's own records: video/lifts.cpp;
            # its palette commit's two moves to the registers watched too, as the guest's board has no rewrites)
            video = []
            for guest in cfg["guests"].split():
                g = load(guest)
                writes = " ".join(g.get("video_writes", "").replace("||", " ").split())
                commit = g.get("video_palette_commit", "").split(":")[0]
                if commit:
                    at = int(commit, 16)
                    writes = (writes + " %06X %06X" % (at, at + 8)).strip()
                video.append("{" + quoted(guest) + ", " + quoted(writes) + "}")
            lines.append("#define GAME_GUEST_VIDEO {" + ", ".join(video) + "}")
        content = "\n".join(lines) + "\n"
        if not os.path.exists(args[1]) or open(args[1]).read() != content:
            os.makedirs(os.path.dirname(args[1]) or ".", exist_ok=True)
            with open(args[1], "w") as f:
                f.write(content)
        return
    if args and args[0] == "--parts":
        # (the games compiled into its program as parts of their own: CMakeLists.txt, build.mk)
        print(" ".join(parts(args[1])))
        return
    if args and args[0] == "--versions":
        # (the sets of the other revisions the game plays: their programs are dumped for the translator, program_<set>.bin)
        print(" ".join(load(g)["rom_set"] for g in versions(args[1])))
        return
    if args and args[0] == "--played-by":
        print(load(args[1]).get("played_by", ""))
        return
    if args and args[0] == "--patched-at":
        # (the instructions the game's patched sets change, for the translator: recomp.py --patches)
        for one, _ in patched(args[1]):
            print("\n".join(one.get("patched_at", "").replace("||", " ").split()))
        return
    if not args:
        sys.exit(__doc__)
    print(load(args[1] if len(args) > 1 else None).get(args[0], ""))


if __name__ == "__main__":
    main()
