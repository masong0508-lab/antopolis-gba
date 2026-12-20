#!/usr/bin/env python3
"""Time the real IWRAM floor builder in mGBA on matched recenter pages.

The benchmark links each revision's unchanged renderer and startup. It uses
the production WAITCNT setting, screenblock 22 and cascaded guest timers.
It does not claim wall-clock time, active-display frame rate or hardware FPS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import struct
import subprocess
from types import SimpleNamespace

from test_editor_roundtrip import EditorEmulator
from test_eye_terrain import ReadOnlyState

PROBE = r"""
#define main legacy_game_main
#include "main.c"
#undef main
EWRAM volatile u32 probe[13];
#define PROBE_PAGES ((volatile u16 (*)[2048])0x06000000)
int main(void) {
    static const s16 pos[6][2] = {{0,0},{32,0},{32,32},{-17,31},{57,-11},{64,64}};
    DISPCNT = 0x0080;
    IO16(0x204) = 0x4317;
    W = H = 96;
    nestx[0] = 19; nesty[0] = 17;
    nestx[1] = 69; nesty[1] = 68;
    for (u8 y = 0; y < H; ++y) for (u8 x = 0; x < W; ++x)
        hgt[y][x] = (u8)(((x * 7u + y * 13u) ^ (x * y)) & 3u);
    for (u8 i = 0; i < 6; ++i) {
        u32 hash = 2166136261u;
        fox = pos[i][0]; foy = pos[i][1];
        IO16(0x106) = 0; IO16(0x104) = 0;
        IO16(0x102) = 0; IO16(0x100) = 0;
        IO16(0x106) = 0x84; IO16(0x102) = 0x80;
        floor_map(EYE_FLOOR_MAP);
        IO16(0x102) = 0;
        probe[i * 2] = ((u32)IO16(0x104) << 16) | IO16(0x100);
        for (u16 j = 0; j < 2048; ++j) {
            u16 p = EYE_FLOOR_MAP[j];
            PROBE_PAGES[i][j] = p;
            hash = (hash ^ (u8)p) * 16777619u;
            hash = (hash ^ (u8)(p >> 8)) * 16777619u;
        }
        probe[i * 2 + 1] = hash;
    }
    probe[12] = 0xa17e1800u;
    for (;;) {}
}
"""

def run(source, core, out):
    out.mkdir(parents=True, exist_ok=True)
    units = out / "probe.c"
    units.write_text(PROBE)
    src = source / "src"
    flags = shlex.split(os.environ.get("ARM_CFLAGS",
        "-mcpu=arm7tdmi -marm -mthumb-interwork -O2 -ffreestanding -fno-builtin -nostdlib -fno-tree-loop-distribute-patterns"))
    prefix = os.environ.get("PREFIX", "arm-none-eabi-")
    elf, rom = out / "probe.elf", out / "probe.gba"
    subprocess.run([prefix + "gcc", *flags, "-I" + str(src), "-T", str(source/"gba.ld"),
                    "-Wl,--gc-sections", str(src/"crt0.s"), str(units),
                    str(src/"logo.c"), "-lgcc", "-o", str(elf)], check=True)
    subprocess.run([prefix + "objcopy", "-O", "binary", elf, rom], check=True)
    subprocess.run(["gbafix", rom, "-tEMPIRE-ANTS", "-cEANT"], check=True)
    syms = subprocess.check_output([prefix + "nm", "-S", elf], text=True)
    addr = next(int(line.split()[0], 16) for line in syms.splitlines()
                if line.endswith(" probe"))
    # The probe reserves six 4 KiB snapshots in otherwise unused VRAM
    # below screenblock 22. Copies are outside the operation timer.
    items = {"probe": (addr, 52), "probe_pages": (0x06000000, 6 * 4096)}
    e = EditorEmulator(rom, core, out)
    try:
        rd = ReadOnlyState(e, SimpleNamespace(items=items))
        e.tick(30)
        states = rd.capture()
        both = [struct.unpack("<13I", rd.array(s,"probe")) for s in states]
        assert both[0] == both[1] and both[0][-1] == 0xa17e1800, both
        pages = rd.array(states[0], "probe_pages")
        assert len(pages) == 6 * 4096 and pages == rd.array(states[1],"probe_pages")
        return {"cycles": both[0][0:12:2], "page_fnv32": both[0][1:12:2],
                "test_rom_sha256": hashlib.sha256(rom.read_bytes()).hexdigest()}, pages
    finally:
        e.lib.retro_unload_game(); e.lib.retro_deinit()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("reference", "candidate", "core", "output"):
        p.add_argument(key, type=Path)
    p.add_argument("--outside-rows", action="store_true",
                   help="Require faster edge pages with bounded in-map overhead")
    a = p.parse_args()
    base, pages0 = run(a.reference.resolve(), a.core.resolve(), a.output.resolve() / "reference")
    cand, pages1 = run(a.candidate.resolve(), a.core.resolve(), a.output.resolve() / "candidate")
    print(json.dumps({"reference":base,"candidate":cand}, indent=2))
    assert pages0 == pages1, "changed page output"
    print(f"All {len(pages0):,} tile bytes exactly match")
    timings = list(zip(base["cycles"], cand["cycles"]))
    if a.outside_rows:
        # The first four worlds have no more than two fully exterior rows.
        # The two southern/outer fixtures must improve by at least 2%.
        assert all(0 < c * 1000 <= b * 1005 for b, c in timings[:4]), "in-map overhead exceeds 0.5%"
        assert all(0 < c * 100 <= b * 98 for b, c in timings[4:]), "edge page did not improve by 2%"
    else:
        assert all(b > c > 0 for b, c in timings), "one page did not get faster"

if __name__ == "__main__":
    main()
