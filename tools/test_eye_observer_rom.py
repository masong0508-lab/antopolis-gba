#!/usr/bin/env python3
"""Cycle through the live solo ANT.EYE queen view using a real mGBA ROM."""
import argparse
import json
from pathlib import Path
import struct

from linked_smoke import A, SELECT, START
from test_editor_roundtrip import EditorEmulator
from test_eye_terrain import ReadOnlyState, Symbols, options_fixture

def row17(reader, state):
    tiles = struct.unpack("<30H", reader.memory(state, 0x0600e800 + 17 * 64, 60))
    glyphs = " 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:!/.-+?<>#@%&^~$[]{}=*"
    return "".join(glyphs[(t & 1023) - 4] if 4 <= (t & 1023) < 4 + len(glyphs) else " "
                   for t in tiles).strip()

def run(rom, elf, core, out):
    out.mkdir(parents=True, exist_ok=True)
    e = EditorEmulator(rom, core, out)
    reader = ReadOnlyState(e, Symbols(elf, rom))
    history = []
    try:
        e.tick(1)
        options_fixture(e)
        e.tick(850)
        e.press(A, released=180)
        e.press(A, released=1500)
        e.press(A, released=100)
        e.press(A, released=100)
        e.press(SELECT, START, released=100)
        for _ in range(50):
            s = reader.capture()[0]
            w = reader.world(s)
            assert w["eye_tab"] and w["display_mode"] == 1, "solo ANT.EYE exited"
            history.append(w["eye_ctl"])
            if w["eye_ctl"] == 255:
                break
            e.press(SELECT, released=10)
        else:
            raise AssertionError("Could not reach the queen observation slot")
        observed = row17(reader, s)
        camera = (w["fox"], w["foy"])
        expected = (w["nestx"][0] - 32, w["nesty"][0] - 32)
        assert all(abs(actual - nest) <= 8 for actual, nest in zip(camera, expected)), ("observer is not near queen", camera, expected)
        assert observed == "QUEEN VIEW - SELECT FOR ANT", ("queen view text", observed)
        e.snapshot("01_queen_observer")
        e.press(SELECT, released=12)
        s = reader.capture()[0]
        resumed = reader.world(s)["eye_ctl"]
        assert resumed != 255, "Select failed to leave observer for living worker"
        e.snapshot("02_return_to_worker")
        e.press(START, released=30)
        assert reader.world(reader.capture()[0])["display_mode"] != 1, "Start did not restore the map"
        result = {"result": "PASS", "scanned_slots": history, "queen_anchor": list(camera),
                  "actual_hud_row": observed, "resumed_worker": resumed, "start_restored_map": True}
        (out / "observer.json").write_text(json.dumps(result, indent=2) + "\n")
        print(result)
    finally:
        e.lib.retro_unload_game()
        e.lib.retro_deinit()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("rom", "elf", "core", "out"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    run(*(getattr(args,key).resolve() for key in ("rom","elf","core","out")))
