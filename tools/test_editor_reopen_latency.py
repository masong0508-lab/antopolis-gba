#!/usr/bin/env python3
"""Count guest video refreshes to the real editor menu on a 96x96 saved map."""
import argparse
import json
from pathlib import Path

from linked_smoke import A, B, START
from test_blueprint_route_rom import open_editor, text_at
from test_editor_roundtrip import EditorEmulator, fixture


def ready(e):
    try:
        text_at(e,0,2,1,"MAP EDITOR","menu ready")
        return True
    except AssertionError:
        return False


def meter(rom, core, out):
    e = EditorEmulator(rom.resolve(), core.resolve(), out.resolve())
    try:
        maps = [fixture(96,96), fixture(96,96)]
        for m in maps:
            m["cells"][90*96+48] = ord("g")
        open_editor(e,maps)
        frame_counts = []
        for _ in range(8):
            assert not ready(e)
            e.keys = [{START},{START}]
            for t in range(1,31):
                e.tick(1)
                if t==3:
                    e.keys = [set(),set()]
                if ready(e):
                    frame_counts.append(t)
                    break
            else:
                raise AssertionError("Map editor menu never rendered")
            e.keys = [set(),set()]
            e.tick(6)
            e.press(B,released=10)
        return frame_counts
    finally:
        e.lib.retro_unload_game()
        e.lib.retro_deinit()


def main():
    p = argparse.ArgumentParser()
    for name in ("baseline","candidate","core","out"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    base = meter(a.baseline,a.core,a.out/"bip11")
    cand = meter(a.candidate,a.core,a.out/"bip12")
    report = {"baseline_frames":base,"candidate_frames":cand,
              "metric":"input to visible MAP EDITOR, mGBA guest refreshes, 96x96 map"}
    (a.out/"reopen-timing.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))
    assert cand[0] == base[0] and sum(cand[1:]) < sum(base[1:]), report


if __name__=="__main__":
    main()
