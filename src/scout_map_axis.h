#ifndef SCOUT_MAP_AXIS_H
#define SCOUT_MAP_AXIS_H

/* Pixel-to-cell map for a 96px preview axis. 255 means outside the grid.
 * extent >= 1, side >= extent, side <= 96. Keep the historical leading
 * padding and floor(pixel * side/96) samples; allow the last fractional
 * edge one actual pixel rather than clipping its final cell. */
static inline unsigned scout_map_axis(unsigned char samples[96],
                                      unsigned extent, unsigned side)
{
    unsigned pad = (96 - extent * 96 / side) / 2;
    unsigned position, remainder = 0, cell = 0;
    for (position = 0; position < pad; ++position) samples[position] = 255;
    for (; position < 96 && cell < extent; ++position) {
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
/* Center of an in-bounds cell; always samples that cell in scout_map_axis. */
static inline unsigned scout_map_pixel_center(unsigned cell, unsigned pad, unsigned side)
{
    unsigned first = (cell * 96 + side - 1) / side;
    unsigned last_exclusive = ((cell + 1) * 96 + side - 1) / side;
    return pad + (first + last_exclusive - 1) / 2;
}
/* Reuse the actual projected spans. Draw long map overlays without two
 * divisions per coordinate for every point (same marker pixels). */
static inline void scout_map_centers(const unsigned char samples[96],
                                     unsigned char centers[96])
{
    unsigned start = 0, end;
    while (start < 96) {
        unsigned cell = samples[start];
        end = start + 1;
        while (end < 96 && samples[end] == cell) ++end;
        if (cell < 96) centers[cell] = (unsigned char)((start + end - 1) / 2);
        start = end;
    }
}
#endif
