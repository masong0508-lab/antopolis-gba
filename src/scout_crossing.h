#ifndef SCOUT_CROSSING_H
#define SCOUT_CROSSING_H

#include <stdint.h>
typedef struct { uint8_t x, y, height; uint16_t steps; } ScoutCrossing;

/* Use two completed, DISCONNECTED distance fields. Since height 2
 * connects every dry neighboring height, an existing 2 never needs a
 * change. Converting 1 or 3 to 2 preserves every old edge and adds any
 * possible new ones, and costs less than reversing 1<->3. For water,
 * elevation 1 is cheapest; elevation 2 dominates elevation 3. Thus
 * even shortest routes using a modified dry cell remain valid, and
 * we can compare candidates without modifying or re-flooding the map. */
static inline int scout_crossing(const uint8_t *ground, const uint16_t *home,
                                 const uint16_t *red, unsigned stride,
                                 unsigned width, unsigned rows, ScoutCrossing *out)
{
    unsigned x, y, best = 4, shortest = UINT16_MAX;
    for (y = 0; y < rows; ++y) for (x = 0; x < width; ++x) {
        static const int8_t dx[] = {0, -1, 1, 0}, dy[] = {-1, 0, 0, 1};
        unsigned i, at = y * stride + x, old = ground[at];
        unsigned h_any = UINT16_MAX, r_any = UINT16_MAX;
        unsigned h_sand = UINT16_MAX, r_sand = UINT16_MAX;
        unsigned op, dist, wanted;
        if (old == 2 || home[at] == 0 || red[at] == 0) continue;
        for (i = 0; i < 4; ++i) {
            int nx = (int)x + dx[i], ny = (int)y + dy[i];
            unsigned q, h, r, g;
            if (nx < 0 || ny < 0 || (unsigned)nx >= width || (unsigned)ny >= rows) continue;
            q = (unsigned)ny * stride + (unsigned)nx;
            g = ground[q];
            if (!g) continue;
            h = home[q]; r = red[q];
            if (h < h_any) h_any = h;
            if (r < r_any) r_any = r;
            if (g <= 2) {
                if (h < h_sand) h_sand = h;
                if (r < r_sand) r_sand = r;
            }
        }
        if (h_any == UINT16_MAX || r_any == UINT16_MAX) continue;
        if (!old && h_sand != UINT16_MAX && r_sand != UINT16_MAX) {
            wanted = 1; op = 1; dist = h_sand + r_sand + 2;
        } else {
            wanted = 2; op = old ? 1 : 2; dist = h_any + r_any + 2;
        }
        if (op < best || (op == best && dist < shortest)) {
            *out = (ScoutCrossing){(uint8_t)x,(uint8_t)y,(uint8_t)wanted,(uint16_t)dist};
            best = op; shortest = dist;
        }
    }
    return best < 4;
}
/* The proposed cell is not actually painted. Select the legal first step
 * for its proposed height, then the caller can follow the unmodified field
 * all the way downhill. Match the crossing scan's stable tie order. */
static inline int scout_crossing_arm(const uint8_t *ground, const uint16_t *field,
                                     unsigned stride, unsigned width, unsigned rows,
                                     const ScoutCrossing *cross, uint8_t *ox, uint8_t *oy)
{
    static const int8_t dx[] = {0, -1, 1, 0}, dy[] = {-1, 0, 0, 1};
    unsigned i, best = UINT16_MAX;
    for (i = 0; i < 4; ++i) {
        int x = cross->x + dx[i], y = cross->y + dy[i];
        unsigned at, g;
        if (x < 0 || y < 0 || (unsigned)x >= width || (unsigned)y >= rows) continue;
        at = (unsigned)y * stride + (unsigned)x;
        g = ground[at];
        if (!g || g + 1 < cross->height || cross->height + 1u < g || field[at] >= best) continue;
        best = field[at];
        *ox = (uint8_t)x;
        *oy = (uint8_t)y;
    }
    return best != UINT16_MAX;
}
#endif
