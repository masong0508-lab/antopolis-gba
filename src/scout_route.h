#ifndef SCOUT_ROUTE_H
#define SCOUT_ROUTE_H

#include <stdint.h>

/* Walk downhill in a completed, terrain-matched home-distance field.
 * Reading the field cannot change the editor map, queues, or simulation. */
static inline int scout_route_prev(const uint8_t *height, const uint16_t *distance,
                                   unsigned stride, unsigned width, unsigned rows,
                                   uint8_t x, uint8_t y, uint8_t *out_x, uint8_t *out_y)
{
    static const int8_t dx[] = {0, -1, 1, 0}, dy[] = {-1, 0, 0, 1};
    unsigned i, at, d, ground;
    if (x >= width || y >= rows) return 0;
    at = y * stride + x;
    ground = height[at];
    d = distance[at];
    if (!ground || !d || d == UINT16_MAX || d >= width * rows) return 0;
    for (i = 0; i < 4; ++i) {
        int nx = x + dx[i], ny = y + dy[i];
        unsigned n, other;
        if (nx < 0 || ny < 0 || (unsigned)nx >= width || (unsigned)ny >= rows) continue;
        n = (unsigned)ny * stride + (unsigned)nx;
        other = height[n];
        if (distance[n] != d - 1 || !other || other + 1 < ground || ground + 1 < other) continue;
        *out_x = (uint8_t)nx;
        *out_y = (uint8_t)ny;
        return 1;
    }
    return 0;
}
#endif
