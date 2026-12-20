#!/usr/bin/env python3
"""Compare actual ANT.EYE HUD updates, complete tile rows, and guest timers."""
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
    ant[0].x = 32; ant[0].y = 32; ant[0].alive = 1;
    ehas_f = 1; efx = 34; efy = 32;
    hgt[32][32] = hgt[32][33] = hgt[33][32] = 1;
    ov_clear();
    for (u8 i = 0; i < 6; ++i) {
        u32 hash = 2166136261u;
        u8 fa = i < 3 ? 0 : 64;
        if (i == 2) { ant[0].carry = 1; ++stock[0]; ++mana; }
        if (i == 3) { hgt[33][32] = 0; }
        if (i == 4) { eye_aux_mark(fa, -8, 0, '?', 14, 0); }
        if (i == 5) ov_clear();
        IO16(0x106) = 0; IO16(0x104) = 0;
        IO16(0x102) = 0; IO16(0x100) = 0;
        IO16(0x106) = 0x84; IO16(0x102) = 0x80;
        eye_compass(fa,32,32,ant[0].carry);
        eye_panel(0,3,0,32*256+128,32*256+128,fa);
        IO16(0x102) = 0;
        probe[i*2] = ((u32)IO16(0x104) << 16) | IO16(0x100);
        for (u16 j = 0; j < 640; ++j) {
            u16 p = BGMAP1[j];
            PROBE_PAGES[i][j] = p;
            hash = (hash ^ p) * 16777619u;
        }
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
    assert b==c, "ANT.EYE HUD tile output changed unexpectedly"
    assert live["cycles"][1] < ref["cycles"][1]
    desc=["cold", "unchanged", "pickup & score", "turn & hazard", "auxiliary removed", "scene invalidation"]
    print(json.dumps({"cases":desc,"reference":ref,"candidate":live,"tile_bytes_equal":6*640*2},indent=2))

if __name__=="__main__":
    main()
