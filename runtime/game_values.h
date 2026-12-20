// SPDX-License-Identifier: GPL-3.0-only
// Copyright (C) 2026 Tommy McLeroy. Part of cps2recomp.
//
// game.cfg's values for the set played. Another revision a game's program plays (games/<id>/game.cfg's played_by) has
// its own values of some keys: where its instructions that write the video's registers are, its graphics' layout, its
// board's options. tools/gamecfg.py writes those it differs on (GAME_VERSION_VALUES); the rest are the game's own.
#pragma once

#include <string>

namespace cps2recomp {

// The set played (its values from then on)
void SetGameValues(const std::string &set);
// The value of game.cfg's `key` for the set played: `own` (the game's own, GAME_<KEY>; "" when it has none) unless the
// set is another revision that has a value of its own ("": none)
const char *GameValue(const char *key, const char *own);
// Whether the set is another revision with values of its own
bool HasGameValues(const std::string &set);

} // namespace cps2recomp
