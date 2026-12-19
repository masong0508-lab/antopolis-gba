#ifndef SCOUT_MAP_AXIS_H
#define SCOUT_MAP_AXIS_H

/* Pixel-to-cell map for a 96px preview axis. 255 means outside the grid.
 * extent >= 1, side >= extent, side <= 96. Match floor(pixel * side/96)
 * and the legacy symmetric padding, with only one division per axis. */
static inline unsigned scout_map_axis(unsigned char samples[96],
                                      unsigned extent, unsigned side)
{
    unsigned pad = (96 - extent * 96 / side) / 2;
    unsigned position, remainder = 0, cell = 0;
    for (position = 0; position < pad; ++position) samples[position] = 255;
    for (; position < 96 - pad && cell < extent; ++position) {
        samples[position] = (unsigned char)cell;
        remainder += side;
        if (remainder >= 96) {
            remainder -= 96;
            ++cell;
        }
    }
    for (; position < 96; ++position) samples[position] = 255;
    return pad;
}
#endif
