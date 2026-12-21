#!/usr/bin/env python3
"""Check loaded HBlank floor and scrolling skyline present the same pose."""
import argparse
import hashlib
import json
import pathlib
import struct

from linked_smoke import A, LEFT, RIGHT, SELECT, START, UP
from test_editor_roundtrip import EditorEmulator
from test_eye_terrain import ReadOnlyState, Symbols, options_fixture

def run(rom, elf, core, out):
    e = EditorEmulator(rom, core, out)
    symbols = Symbols(elf, rom)
    reader = ReadOnlyState(e, symbols)
    sine = struct.unpack_from("<256h", rom.read_bytes(), symbols.items["SINT"][0] - 0x08000000)
    table, _ = symbols.items["m7t"]
    stride = 161 * 16
    pointers = {table+16:table, table+stride+16:table+stride}
    rows = (65, 68, 74, 95)
    angles = {}
    for chase in (0,1):
        q = [(516096 // (2*y-83) if chase else 129024 // (2*y-127))*4//3 for y in rows]
        angles[chase] = {tuple((pa & 65535, pc & 65535) for pa, pc in
                              (((-v*sine[a])>>16, (v*sine[(a+64)&255])>>16) for v in q)):a
                         for a in range(256)}
        assert len(angles[chase]) == 256
    def io(state, off, count):
        return int.from_bytes(reader.memory(state, 0x04000000+off, count), "little")
    observed, mismatch = [set(), set()], [[], []]
    samples = [0,0]
    try:
        e.tick(1)
        options_fixture(e)
        import ctypes
        ptr, _ = e.memory(1)
        ctypes.memmove(ptr+9342,b"VW\x01\xfe",4)
        e.tick(850)
        e.press(A,released=180); e.press(A,released=1500)
        e.press(A,released=100); e.press(A,released=100)
        e.press(SELECT,START,released=100)
        for keys, count in (({RIGHT},100), ({LEFT,UP},100), ({SELECT,RIGHT},95), (set(),35)):
            e.keys = [keys, keys]
            for _ in range(count):
                e.tick(1)
                for port, state in enumerate(reader.capture()):
                    assert io(state,0,2)&7 == 1
                    source = io(state,0xB0,4)
                    assert source in pointers, hex(source)
                    vectors = tuple(struct.unpack("<H2xH2x", reader.memory(state,pointers[source]+16*y,8))
                                    for y in rows)
                    chase = 1-port
                    a = angles[chase][vectors]
                    observed[port].add(a)
                    expected = (a*5+(a>>2)) & 511
                    actual = io(state,0x10,2)&511
                    samples[port] += 1
                    if actual != expected: mismatch[port].append((samples[port], a, expected, actual))
        summary = {"rom_sha256":hashlib.sha256(rom.read_bytes()).hexdigest(),"samples":samples,
                   "distinct_camera_headings":[len(v) for v in observed], "mismatch_count":[len(v) for v in mismatch],
                   "first_mismatches":[v[:8] for v in mismatch]}
        print(summary)
        (out/"report.json").write_text(json.dumps(summary,indent=2)+"\n")
        assert min(map(len,observed))>40 and not any(mismatch), summary
    finally:
        e.save_and_quit()

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("rom","elf","core"): p.add_argument(n,type=pathlib.Path)
    p.add_argument("--out",required=True,type=pathlib.Path)
    a=p.parse_args(); a.out.mkdir(parents=True,exist_ok=True)
    run(a.rom.resolve(),a.elf.resolve(),a.core.resolve(),a.out.resolve())
