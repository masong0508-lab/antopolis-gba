#!/usr/bin/env python3
"""Measure the renderer in paused mGBA: identical authored 32x32 editor preview."""
import argparse
import json
from pathlib import Path

from linked_smoke import A, B, UP
from test_blueprint_route_rom import map_editor_menu, open_editor
from test_editor_roundtrip import EditorEmulator, fixture
from test_scout_map_rom import map_pixels


def measurements(rom,core,out):
    dev=EditorEmulator(rom.resolve(),core.resolve(),out.resolve())
    timings=[]
    final=None
    try:
        open_editor(dev,[fixture(32,32),fixture(32,32)])
        for _ in range(6):
            map_editor_menu(dev)
            for _ in range(3):
                dev.press(UP)
            dev.keys=[{A},{A}]
            captures=[]
            for t in range(24):
                dev.tick(1)
                frame=bytearray(map_pixels(dev))
                # Ignore the pulsing editor cursor sprite. In this authored
                # 32x32 fixture the entry cursor (6,24) projects to (19,73).
                for port in range(2):
                    for y in range(64,83):
                        pos=(port*96*96+y*96+10)*2
                        frame[pos:pos+38]=bytes(38)
                captures.append(bytes(frame))
                if t==2:
                    dev.keys=[set(),set()]
            stable=captures[-1]
            assert stable!=captures[0] and all(x==stable for x in captures[-5:])
            first=next(i+1 for i in range(len(captures)) if all(x==stable for x in captures[i:]))
            timings.append(first)
            if final is not None:
                assert stable == final
            final=stable
            dev.press(B)
    finally:
        dev.lib.retro_unload_game()
        dev.lib.retro_deinit()
    return timings, final


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("baseline","candidate","core","out"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    base, reference=measurements(a.baseline,a.core,a.out/"bip12")
    cand, result=measurements(a.candidate,a.core,a.out/"bip13")
    assert result==reference
    report={"old":base,"new":cand,"metric":"mGBA input-to-complete 96px minimap video refreshes; stable pixels unchanged"}
    (a.out/"preview-timing.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))
    assert sum(cand) <= sum(base), report
