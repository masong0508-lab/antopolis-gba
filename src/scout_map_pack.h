#ifndef SCOUT_MAP_PACK_H
#define SCOUT_MAP_PACK_H

#include <stdint.h>
typedef uint8_t (*ScoutColor)(uint8_t x, uint8_t y);

/* Package one 96-pixel terrain row into GBA 4bpp tile words without
 * reclassifying a replicated world cell across a pixel/tile boundary. */
static inline void scout_map_pack(uint32_t packed[12], const uint8_t xs[96],
                                  uint8_t y, ScoutColor color_at)
{
    unsigned tx, x;
    uint8_t prev = 255, color = 0;
    for (tx = 0; tx < 12; ++tx) {
        uint32_t word = 0;
        if (y != 255) for (x = 0; x < 8; ++x) {
            uint8_t cx = *xs++;
            if (cx != prev) {
                prev = cx;
                color = cx == 255 ? 0 : color_at(cx, y);
            }
            word |= (uint32_t)color << (4*x);
        }
        packed[tx] = word;
    }
}
#endif
