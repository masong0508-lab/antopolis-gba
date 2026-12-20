#!/usr/bin/env python3
"""Compare actual ANT.EYE scenery passes, all OAM words, and guest timers."""
import argparse
import json
from pathlib import Path

import test_eye_floor_recenter_cycles as bench

bench.PROBE = r"""
#define main legacy_game_main
#include "main.c"
#undef main
EWRAM volatile u32 probe[13];
#define PROBE_PAGES ((volatile u16 (*)[2048])0x06000000)
int main(void) {
    DISPCNT = 0x0080;
    IO16(0x204) = 0x4317;
    W = H = 96;
    nestx[0] = 16; nesty[0] = 23;
    nestx[1] = 69; nesty[1] = 68;
    for (u8 y = 0; y < H; ++y)
      for (u8 x = 0; x < W; ++x)
        hgt[y][x] = (u8)(((x * 7u + y * 13u) ^ (x * y)) & 3u);
    for (u8 y = 3; y < 62; y += 3)
      for (u8 x = 3; x < 65; x += 4)
        food[y][x] = (u8)(1 + ((x ^ y) & 3u));
    for (u8 n = 0; n < MAXA; ++n) {
        ant[n].x = ant[n].ox = 34 + n % 10;
        ant[n].y = ant[n].oy = 33 + n / 10;
        ant[n].alive = 1;
        ant[n].team = n & 1;
    }
    for (u16 j = 0; j < 512; ++j) oam[j] = (u16)(0x43u * j + 17u);
    for (u8 i = 0; i < 6; ++i) {
        u32 hash = 2166136261u;
        u8 fa = i == 4 ? 128 : i == 2 ? 219 : i == 5 ? 91 : 0;
        s32 cx = i >= 4 ? 7 * 256 + 128 : 32 * 256 + 128;
        s32 cy = i == 5 ? 93 * 256 + 128 : 32 * 256 + 128;
        if (i == 2) ant[0].carry = 1;
        if (i == 3) for (u8 n = 10; n < MAXA; ++n) ant[n].alive = 0;
        if (i == 5) {
            for (u8 n = 0; n < MAXA; ++n) ant[n].alive = 0;
            for (u16 j = 0; j < 512; j += 4) oam[j] = 0;
        }
        IO16(0x106) = 0; IO16(0x104) = 0;
        IO16(0x102) = 0; IO16(0x100) = 0;
        IO16(0x106) = 0x84; IO16(0x102) = 0x80;
        eye_render(fa,cx,cy,0,0,0,(u8)(i == 1 || i == 4),
                   cx,cy,fa,0);
        IO16(0x102) = 0;
        probe[i*2] = ((u32)IO16(0x104) << 16) | IO16(0x100);
        for (u16 j = 0; j < 512; ++j) {
            u16 p = oam[j];
            PROBE_PAGES[i][j] = p;
            hash = (hash ^ p) * 16777619u;
        }
        PROBE_PAGES[i][512] = (u16)(efx | efy << 8);
        PROBE_PAGES[i][513] = ehas_f;
        probe[i*2+1] = hash;
    }
    probe[12] = 0xa17e1800u;
    for (;;) {}
}
"""

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("reference", "candidate", "core", "output"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    ref,b=bench.run(a.reference.resolve(),a.core.resolve(),a.output.resolve()/"reference")
    live,c=bench.run(a.candidate.resolve(),a.core.resolve(),a.output.resolve()/"candidate")
    assert b==c, "ANT.EYE scenery OAM output changed unexpectedly"
    timings = zip(ref["cycles"],live["cycles"])
    assert all(0 < c <= b for b,c in timings), (ref,live)
    assert sum(live["cycles"]) < sum(ref["cycles"]), (ref,live)
    desc=["food and terrain in first person", "food and terrain in chase", "diagonal carried food", "sparse workers", "left map edge", "bottom edge, poisoned prior OAM"]
    print(json.dumps({"cases":desc,"reference":ref,"candidate":live,"exact_oam_bytes":6*512*2,"exact_food_compass_bytes":6*4},indent=2))

if __name__=="__main__":
    main()
