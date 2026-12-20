#!/usr/bin/env python3
"""Check real double-buffered ANT.EYE affine reuse with mGBA guest timers."""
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
    view_init();
    m7_sky(m7t[0]); m7_sky(m7t[1]);
    fox = -4; foy = 9;
    for (u8 i = 0; i < 6; ++i) {
        u32 hash = 2166136261u;
        u8 slot = i >= 2, chase = i >= 3;
        M7 *t = m7t[slot];
        if (i == 5) ++fox;
        IO16(0x106) = 0; IO16(0x104) = 0;
        IO16(0x102) = 0; IO16(0x100) = 0;
        IO16(0x106) = 0x84; IO16(0x102) = 0x80;
        m7_project(t, 178, 4900, 7741, chase);
        IO16(0x102) = 0;
        probe[i*2] = ((u32)IO16(0x104) << 16) | IO16(0x100);
        const u8 *bytes = (const u8 *)t;
        for (u16 j = 0; j < sizeof m7t[0]/2; ++j) {
            u16 p = (u16)(bytes[j*2] | ((u16)bytes[j*2+1] << 8));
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
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("reference", "candidate", "core", "output"):
        p.add_argument(key,type=Path)
    a=p.parse_args()
    old,b=bench.run(a.reference.resolve(),a.core.resolve(),a.output.resolve()/"reference")
    new,c=bench.run(a.candidate.resolve(),a.core.resolve(),a.output.resolve()/"candidate")
    assert b==c, "affine scanline bytes changed"
    assert all(new["cycles"][i]<old["cycles"][i]/10 for i in (1,4)), (old,new)
    print(json.dumps({"cases":["first-person cold","first-person hit","second buffer cold",
                              "chase lens changed","chase hit","page origin changed"],
                      "reference":old,"candidate":new,"affine_bytes_equal":6*161*16},indent=2))

if __name__=="__main__":
    main()
