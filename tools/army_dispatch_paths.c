/* Compiled with the live functions by test_army_dispatch.py. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef uint8_t u8;
typedef uint16_t u16;
typedef int16_t s16;
typedef int8_t s8;
static const s8 DX[]={1,-1,0,0}, DY[]={0,0,1,-1};
#define MAXW 128
#define MAXH 96
#define NOPATH UINT16_MAX
#define IWRAMF
#define W mw
#define H mh
static u8 mw, mh, nestx[2], nesty[2], hgt[MAXH][MAXW], bj_t, bj_again, pdirty;
static u16 dbuf[3][MAXH][MAXW], (*dnp[2])[MAXW] = {dbuf[0], dbuf[1]};
static u16 (*bj_d)[MAXW], bj_hd, bj_tl, bq[MAXW * MAXH], efld[MAXH][MAXW];

/* PRODUCTION */

static void check_field(u16 field[MAXH][MAXW], int sx, int sy) {
    /* Coordinates and reverse neighbour order are independent of the game's
       packed 128-column cells and its breadth-first work queue. */
    struct point { int x, y; } queue[MAXW * MAXH];
    static const int delta[4][2] = {{0,-1}, {0,1}, {-1,0}, {1,0}};
    u16 expected[MAXH][MAXW];
    int head = 0, tail = 1;
    memset(expected, 255, sizeof expected);
    expected[sy][sx] = 0;
    queue[0] = (struct point){sx, sy};
    while (head < tail) {
        struct point p = queue[head++];
        for (int i = 0; i < 4; ++i) {
            int x = p.x + delta[i][0], y = p.y + delta[i][1];
            if (x < 0 || y < 0 || x >= mw || y >= mh) continue;
            if (!hgt[y][x] || abs(hgt[y][x] - hgt[p.y][p.x]) > 1) continue;
            if (expected[y][x] == NOPATH) {
                expected[y][x] = expected[p.y][p.x] + 1;
                queue[tail++] = (struct point){x, y};
            }
        }
    }
    for (int y = 0; y < mh; ++y) for (int x = 0; x < mw; ++x) {
        if (field[y][x] != expected[y][x]) {
            fprintf(stderr, "%dx%d from (%d,%d) at (%d,%d): got %u, expected %u\n",
                    mw, mh, sx, sy, x, y, field[y][x], expected[y][x]);
            exit(1);
        }
    }
}

static void scenario(int team, int budget, int uneven) {
    army_route_changed();
    int orders = 0, changed_queue = 0, tx = 0, ty = 0;
    memset(hgt, 2, sizeof hgt);
    if (uneven) {
        for (int y = 0; y < mh; y++) {
            if (y != mh / 2) hgt[y][mw / 3] = 0;
            if (y != mh / 3) hgt[y][2 * mw / 3] = 4;
        }
        /* An isolated tile behind cliffs, plus a walkable slope. */
        hgt[4][4] = 4;
        hgt[7][8] = 3;
    }
    nestx[0] = nesty[0] = 1;
    nestx[1] = mw - 2; nesty[1] = mh - 2;
    bj_t = 255; bj_again = 0; pdirty = 1;
    do {
        bfs_tick(budget);
        if (team == bj_t && bj_hd > 0 && orders < 2) {
            u16 active[MAXW * MAXH], length = bj_tl - bj_hd;
            memcpy(active, bq + bj_hd, length * sizeof *bq);
            tx = orders ? 4 : mw - 4; ty = orders ? 4 : 3;
            efield(tx, ty);
            changed_queue |= memcmp(active, bq + bj_hd, length * sizeof *bq) != 0;
            check_field(efld, tx, ty);
            orders++;
        }
    } while (bj_t != 255);
    for (int t = 0; t < 2; ++t) check_field(dnp[t], nestx[t], nesty[t]);
    assert(!changed_queue);
    if (team >= 0) {
        assert(orders == 2);
        check_field(efld, tx, ty);
    }
}

int main(void) {
    static const int sizes[][2] = {{32,32},{64,64},{96,96},{48,32},{128,96}};
    static const int budgets[] = {1,200,250,450};
    assert(sizeof gen_scratch == 38400);
    for (unsigned s = 0; s < sizeof sizes / sizeof sizes[0]; s++) {
        mw = sizes[s][0]; mh = sizes[s][1];
        for (int uneven = 0; uneven <= 1; uneven++) {
            for (unsigned b = 0; b < sizeof budgets / sizeof budgets[0]; b++) {
                for (int t = -1; t < 2; t++) scenario(t, budgets[b], uneven);
            }
        }
    }
    puts("Army routes: both sliced nest fields, live queues and repeated orders match independent reference (120 scenarios)");
}
