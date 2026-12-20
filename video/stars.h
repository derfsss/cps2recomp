// SPDX-License-Identifier: GPL-3.0-only
// Copyright (C) 2026 cps2recomp contributors. Part of cps2recomp.
//
// A CPS-1's starfield (Strider, Forgotten Worlds): two layers of stars behind the scroll screens and the objects, drawn
// over the backdrop. Each is 16 columns of 256 stars, a byte each in the first 0x8000 bytes of the graphics ROMs (the
// first layer's at 8n + 4, the second's at 8n): the low five bits move the star across its column of 32 pixels (0x0F:
// no star there), the top three bits are its colour; a star blinks through 16 pens of its colour (15 with bit 7), a
// pen every 16 frames. The first layer is scrolled by CPS-A's stars 2 registers (0x1C, 0x1E) and drawn with palette
// page 5; the second by stars 1 (0x18, 0x1A), with page 4, over the first. The layer control's bits that switch them on
// are the board's (game.cfg's `board = ... stars=AA,BB`: Board::stars).
//
// The hardware facts follow MAME's cps1_render_stars (cps1_v.cpp, BSD-3-Clause, Paul Leaman et al.).
#pragma once

#include <cstddef>
#include <cstdint>

namespace cps2recomp::stars {

// The star of a layer (0 the first, page 5; 1 the second, page 4) on a raster line (0-261) in column `c` (0-15): its
// raster column (0-511) and pen, or false for none
inline bool Star(const uint8_t *graphics, size_t size, int layer, int c, int rasterLine, uint16_t scrollX, uint16_t scrollY,
                 uint64_t frame, int &column, uint16_t &pen) {
    const unsigned offs = static_cast<unsigned>(c) * 256 + ((static_cast<unsigned>(rasterLine) + scrollY) & 0xFF);
    const size_t at = 8 * static_cast<size_t>(offs) + (layer == 0 ? 4 : 0);
    if (at >= size) {
        return false;
    }
    const unsigned col = graphics[at];
    if ((col & 0x1F) == 0x0F) {
        return false;
    }
    column = static_cast<int>((static_cast<unsigned>(c) * 32 - scrollX + (col & 0x1F)) & 0x1FF);
    const unsigned count = static_cast<unsigned>((frame / 16) % ((col & 0x80) ? 15 : 16));
    pen = static_cast<uint16_t>((layer == 0 ? 0xA00 : 0x800) + ((col & 0xE0) >> 1) + count);
    return true;
}

// A line's stars over its pens (`width` pixels, the first at raster column `left`): `on`, bit 0 the first layer, bit 1 the
// second; `scroll`, CPS-A's words 0x0C-0x0F (stars 1 across and down, stars 2 across and down)
inline void Line(const uint8_t *graphics, size_t size, unsigned on, const uint16_t *scroll, uint64_t frame, int rasterLine,
                 int left, int width, uint16_t *pens) {
    if (!graphics || !on) {
        return;
    }
    for (int layer = 0; layer < 2; layer++) {
        if (!((on >> layer) & 1)) {
            continue;
        }
        const uint16_t x = scroll[layer == 0 ? 2 : 0], y = scroll[layer == 0 ? 3 : 1];
        for (int c = 0; c < 16; c++) {
            int column;
            uint16_t pen;
            if (Star(graphics, size, layer, c, rasterLine, x, y, frame, column, pen)) {
                // (the raster is 512 columns: a picture wider than the board's sees a star once, where it is)
                const int at = column - left;
                if (at >= 0 && at < width) {
                    pens[at] = pen;
                }
            }
        }
    }
}

// The stars' bytes in the graphics (`at`: Board::starsAt), and how many there are from there
inline const uint8_t *Bytes(const uint8_t *graphics, size_t size, uint32_t at, size_t &left) {
    left = graphics && at < size ? size - at : 0;
    return left ? graphics + at : nullptr;
}

// Which of the layers the layer control switches on (`enable`: Board::stars, 0 none)
inline unsigned On(uint16_t layerControl, const uint8_t *enable) {
    return ((enable[0] && (layerControl & enable[0])) ? 1u : 0u) | ((enable[1] && (layerControl & enable[1])) ? 2u : 0u);
}

} // namespace cps2recomp::stars
