#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Tommy McLeroy. Part of cps2recomp.
#
# A game compiled into another game's program as a part of its own (game.cfg's played_by, for a game with sources of
# its own: CMakeLists.txt's game parts). Its objects (the files that take its headers, and its sources) are linked into
# one object, and every name defined there is given the game's id in front (ID__name), but for those the toolkit's
# objects define too: the toolkit's own (its inline functions and their state, the C++ library's), which the two games
# share. So the program has each game's own functions, tables and inline code apart, and the toolkit's once; the game's
# main starts the part (--game ID, port/main.cpp). (What the toolkit calls in a game's files, port::DisplayShape,
# Turned and TurnPicture, reads only the toolkit's state: the game's own answer for the part as well.)
#
#   game_part.py --cxx C++ --nm NM --objcopy OBJCOPY [--readelf READELF] --id ID --objects LIST --toolkit LIST --out OBJECT
#
# (LIST: a file with an object's path a line, as CMake's file(GENERATE) writes them)
import argparse
import os
import re
import subprocess
import sys


def listed(path):
    with open(path) as f:
        return [line.strip() for line in f.read().replace(";", "\n").splitlines() if line.strip()]


def defined(nm, objects):
    """The global names the objects define (as the linker knows them: not demangled)"""
    names = set()
    # (a few at a time: a command line has a limit on Windows)
    for at in range(0, len(objects), 40):
        out = subprocess.run([nm, "-g", "--defined-only", "-P"] + objects[at:at + 40], capture_output=True, text=True)
        if out.returncode:
            sys.exit("game_part.py: %s: %s" % (nm, out.stderr.strip()))
        for line in out.stdout.splitlines():
            parts = line.split()
            # (NAME TYPE [VALUE SIZE]; a line naming an archive's member or an object ends with ':')
            if len(parts) >= 2 and not parts[0].endswith(":") and parts[1] not in ("U", "w", "v"):
                names.add(parts[0])
    return names


def groups(readelf, objects):
    """The objects' groups, by name: each one's sections (their numbers, in a single object)"""
    found = {}
    for at in range(0, len(objects), 40):
        out = subprocess.run([readelf, "-g", "-W"] + objects[at:at + 40], capture_output=True, text=True).stdout
        name = None
        for line in out.splitlines():
            head = re.match(r"\s*COMDAT group section \[\s*\d+\] `[^']*' \[([^\]]+)\]", line)
            if head:
                name = head.group(1)
                found.setdefault(name, set())
                continue
            member = re.match(r"\s*\[\s*(\d+)\]\s+\S", line)
            if name and member:
                found[name].add(int(member.group(1)))
    return found


def symbols(readelf, obj):
    """The global names an object defines, each with its section's number"""
    out = subprocess.run([readelf, "-s", "-W", obj], capture_output=True, text=True).stdout
    found = []
    for line in out.splitlines():
        parts = line.split()
        # (Num: Value Size Type Bind Vis Ndx Name)
        if len(parts) >= 8 and parts[0].endswith(":") and parts[4] in ("GLOBAL", "WEAK", "UNIQUE") and parts[6].isdigit():
            found.append((parts[7], int(parts[6])))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cxx", required=True)
    ap.add_argument("--nm", required=True)
    ap.add_argument("--objcopy", required=True)
    ap.add_argument("--readelf", default="", help="for ELF objects: their groups (COMDAT)")
    ap.add_argument("--id", required=True)
    ap.add_argument("--objects", required=True)
    ap.add_argument("--toolkit", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    objects = listed(args.objects)
    linked = args.out + ".linked.o"
    responses = args.out + ".objects.rsp"
    with open(responses, "w") as f:
        f.write("\n".join('"%s"' % o.replace("\\", "/") for o in objects) + "\n")
    # (one object: a partial link, which keeps the names nothing in it defines for the program's own link)
    run = subprocess.run([args.cxx, "-r", "-nostdlib", "-o", linked, "@" + responses], capture_output=True, text=True)
    if run.returncode:
        sys.exit("game_part.py: the partial link: %s" % run.stderr.strip())
    toolkit = listed(args.toolkit)
    shared = defined(args.nm, toolkit)
    own = defined(args.nm, [linked]) - shared
    if args.readelf:
        # Inline code is in groups (ELF's COMDAT: the program keeps one group of each name, and drops the others whole).
        # A group the toolkit has too keeps its name and its names, as the toolkit's are: the toolkit's inline code and
        # its state, once in the program. The others are renamed with what is in them, so that this part's group never
        # stands in for one of the game's own of the same name
        shared |= set(groups(args.readelf, toolkit))
        found = groups(args.readelf, [linked])
        kept = {section for name, sections in found.items() if name in shared for section in sections}
        own = {name for name, section in symbols(args.readelf, linked) if name not in shared and section not in kept}
        own |= {name for name in found if name not in shared}
    renames = args.out + ".names.txt"
    with open(renames, "w") as f:
        f.write("".join("%s %s__%s\n" % (name, args.id, name) for name in sorted(own)))
    run = subprocess.run([args.objcopy, "--redefine-syms=" + renames, linked, args.out], capture_output=True, text=True)
    if run.returncode:
        sys.exit("game_part.py: %s: %s" % (args.objcopy, run.stderr.strip()))
    entry = "cps2recomp_game_main"
    if entry not in own:
        sys.exit("game_part.py: the part defines no %s (port/main.cpp)" % entry)
    os.remove(linked)
    print("game_part.py: %s: %d objects, %d names its own" % (args.id, len(objects), len(own)))


if __name__ == "__main__":
    main()
