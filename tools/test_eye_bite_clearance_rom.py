#!/usr/bin/env python3
"""Bite a red queen across either a connected or a blocked corner."""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path

from linked_smoke import A, DOWN, LEFT, SELECT, START
from test_editor_roundtrip import EditorEmulator, MYO, record
from test_eye_terrain import ReadOnlyState, Symbols, options_fixture


def run(rom, elf, core, out, blocked):
    e = EditorEmulator(rom, core, out)
    reader = ReadOnlyState(e, Symbols(elf, rom))
    try:
        e.tick(1)
        options_fixture(e)
        # Both nest tiles are reachable by a wider path. The short
        # diagonal itself crosses two flooded shoulders on one build.
        # The queen fixtures contain no combat/damage state overrides.
        cells = bytearray(b"w" * 1024)
        for x, y in ((4,25), (5,25), (6,25), (6,26), (6,27)):
            cells[y*32+x] = ord("g")
        if not blocked:
            cells[26*32+5] = cells[27*32+4] = ord("g")
        cells[26*32+4], cells[27*32+5] = b"YR"
        data = record({"width":32, "height":32, "cells":cells})
        for port in (0, 1):
            ptr, _ = e.memory(port)
            ctypes.memmove(ptr + MYO, data, len(data))
        e.tick(850); e.press(A, released=120); e.press(DOWN); e.press(LEFT)
        e.press(A, released=700); e.press(A, released=100)
        # Acknowledge the normal free-play objective card.
        e.press(A, released=3)
        e.press(SELECT, START, released=10)
        # Trace only real cart state; the mapped coordinates are from that ELF.
        def state():
            w = reader.world(st := reader.capture()[0])
            i = w["eye_ctl"]
            ant = w["ant"][i*10:i*10+10]
            return {"eye": i, "ant_xy": list(ant[:2]), "team": ant[2] if ant else None,
                    "qhp": list(reader.array(st,"qhp")[:2]),
                    "enemy_nest":[w["nestx"][1],w["nesty"][1]],
                    "heights": [w["hgt"][y*128+x] for x,y in ((4,26),(5,26),(4,27),(5,27))],
                    "display_mode": w["display_mode"]}
        before=state()
        e.snapshot("before")
        e.press(A, released=8)
        after=state()
        if not blocked:
            for _ in range(8):
                if after["qhp"][1] < before["qhp"][1]: break
                e.tick(20); e.press(A, released=8); after=state()
        e.snapshot("after")
        assert before["display_mode"]==1 and before["eye"]<48, before
        assert before["ant_xy"]==[4,26] and before["enemy_nest"]==[5,27], before
        assert before["heights"]==([2,0,0,2] if blocked else [2,2,2,2]), before
        assert after["qhp"][1]==before["qhp"][1]-(not blocked), (
            "queen health changed across blocked corner" if blocked else "reachable bite did not land", before, after)
        return {"blocked":blocked,"before":before,"after":after}
    finally:
        e.lib.retro_unload_game()
        e.lib.retro_deinit()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("rom","elf","core","out"): p.add_argument(k,type=Path)
    a=p.parse_args()
    rom,elf,core,out=(getattr(a,k).resolve() for k in ("rom","elf","core","out"))
    cases=[run(rom,elf,core,out/str(i),i) for i in (True,False)]
    result={"result":"PASS","rom_sha256":hashlib.sha256(rom.read_bytes()).hexdigest(),"cases":cases}
    (out/"bite.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)
