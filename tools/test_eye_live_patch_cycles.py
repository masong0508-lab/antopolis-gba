#!/usr/bin/env python3
"""Compare live single-cell and multi-cell ANT.EYE patches with guest timers."""
import test_eye_floor_recenter_cycles as bench

bench.PROBE = r"""
#define main legacy_game_main
#include "main.c"
#undef main
EWRAM volatile u32 probe[13];
#define PROBE_PAGES ((volatile u16 (*)[2048])0x06000000)
int main(void) {
    static const s16 views[6][2] = {{0,0},{1,0},{-11,2},{8,7},{11,12},{32,32}};
    static const u8 xy[6][2] = {{12,20},{12,20},{0,21},{8,8},{21,17},{93,93}};
    DISPCNT = 0x0080;
    IO16(0x204) = 0x4317;
    W = H = 96;
    nestx[0] = 17; nesty[0] = 23;
    nestx[1] = 69; nesty[1] = 68;
    eye_tab = m7t[0]; /* presentation cache active; not drawing frames */
    for (u8 i = 0; i < 6; ++i) {
        u8 changed[8] = {0};
        u32 hash = 2166136261u;
        u8 ux = xy[i][0], uy = xy[i][1];
        fox = views[i][0]; foy = views[i][1];
        for (u8 y = 0; y < H; ++y) for (u8 x = 0; x < W; ++x)
            hgt[y][x] = (u8)(((x * 7u + y * 13u) ^ (x * y)) & 3u);
        floor_map(EYE_FLOOR_MAP);
        if (i < 3) hgt[uy][ux] ^= 3;
        else {
            u8 y, x;
            for (y = 1; y < 7; ++y) for (x = 1; x < 7; ++x) {
                s16 mx = ux + x - 4, my = uy + y - 4;
                if (mx < 0 || mx >= W || my < 0 || my >= H) continue;
                if (i == 3 && (x + y) % 3 == 0) continue;
                hgt[my][mx] ^= (u8)(1u + ((x + y) & 1u));
                changed[y] |= (u8)(1u << x);
            }
        }
        IO16(0x106) = 0; IO16(0x104) = 0;
        IO16(0x102) = 0; IO16(0x100) = 0;
        IO16(0x106) = 0x84; IO16(0x102) = 0x80;
        if (i < 3) floor_changed(ux, uy);
        else floor_changed_batch((s16)ux - 4, (s16)uy - 4, changed, 8);
        IO16(0x102) = 0;
        probe[i * 2] = ((u32)IO16(0x104) << 16) | IO16(0x100);
        for (u16 j = 0; j < 2048; ++j) {
            u16 p = EYE_FLOOR_MAP[j];
            PROBE_PAGES[i][j] = p;
            hash = (hash ^ (u8)p) * 16777619u;
            hash = (hash ^ (u8)(p >> 8)) * 16777619u;
        }
        probe[i * 2 + 1] = hash;
        floor_map(EYE_FLOOR_MAP);
        for (u16 j = 0; j < 2048; ++j)
            if (EYE_FLOOR_MAP[j] != PROBE_PAGES[i][j]) {
                probe[12] = 0xdead0000u | ((u32)i << 12) | j; for (;;) {}
            }
    }
    probe[12] = 0xa17e1800u;
    for (;;) {}
}
"""

if __name__ == "__main__":
    bench.main()
