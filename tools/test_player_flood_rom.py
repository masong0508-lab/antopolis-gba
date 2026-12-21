#!/usr/bin/env python3
"""Drive the real GBA Flood shortcut using a legal, authored MY MAP."""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
from linked_smoke import A, DOWN, L, LEFT
from test_editor_roundtrip import EditorEmulator, MYO, record
from test_eye_terrain import ReadOnlyState, Symbols, options_fixture


def play(rom, elf, core, out):
    cart = EditorEmulator(rom, core, out)
    reader = ReadOnlyState(cart, Symbols(elf, rom))
    # One of two iterations puts a shallow cell and a berry cliff in
    # range. Other coasts include only water. Existing save format only.
    results = []
    try:
        cart.tick(1)
        options_fixture(cart)
        for port in range(2):
            ptr, _ = cart.memory(port)
            buf = (ctypes.c_ubyte * 9306).from_address(ptr)
            buf[28] = 3  # starting AP 20
            buf[60] = sum(i + v for i, v in enumerate(buf[26:53])) & 255
            terrain = bytearray(b"w" * 1024)
            terrain[26 * 32 + 4] = ord("Y")
            terrain[5 * 32 + 27] = ord("R")
            terrain[24 * 32 + 6] = ord("f")
            terrain[23 * 32 + 6] = ord("s")
            data = record({"width": 32, "height": 32, "cells": terrain})
            ctypes.memmove(ptr + MYO, data, len(data))
        def state():
            s = reader.capture()[0]
            return ({n: reader.value(s, n) for n in ("cx", "cy", "mana", "st_flood", "gt", "fcost", "tev")},
                    reader.array(s, "hgt"), reader.array(s, "food"))
        def flood():
            cart.press(L, released=10)
            return state()
        cart.tick(850)
        cart.snapshot("boot-title")
        cart.press(A, released=120)
        cart.snapshot("game-settings")
        cart.press(DOWN)
        cart.press(LEFT)
        cart.snapshot("map-selection")
        cart.press(A, released=700)
        cart.snapshot("started")
        cart.press(A, released=100)
        cart.snapshot("mission-brief")
        cart.press(A, released=25)
        initial, hgt, food = state()
        assert (initial["cx"], initial["cy"]) == (6, 24), initial
        assert hgt[24 * 128 + 6] == 2 and food[24 * 128 + 6] == 1, "not the authored flood fixture"
        assert hgt[23 * 128 + 6] == 1
        assert initial["mana"] >= initial["fcost"] * 2, initial
        for index in (1, 2):
            before, h0, f0 = state()
            after, h1, f1 = flood()
            assert after["st_flood"] == before["st_flood"] + 1, (before, after)
            assert before["mana"] - after["mana"] in (before["fcost"], before["fcost"] - 1)
            assert h1[24 * 128 + 6] == 2 - index and f1[24 * 128 + 6] == (index == 1)
            changed = {i for i, (a, b) in enumerate(zip(h0, h1)) if a != b}
            assert 24 * 128 + 6 in changed and all(5 <= i % 128 <= 7 and 23 <= i // 128 <= 25 for i in changed), changed
            results.append({"action": f"flood {index}", "changed": sorted(changed), "before": before, "after": after})
            cart.snapshot(f"flood-{index}")
        # Option fixture has passive refill; wait on water until there
        # is enough AP for the old ROM to incorrectly debit it again.
        for _ in range(20):
            if state()[0]["mana"] >= initial["fcost"]:
                break
            cart.tick(100)
        before, h0, _ = state()
        assert before["mana"] >= initial["fcost"], before
        after, h1, _ = flood()
        assert h0 == h1, "water attempt changed heights"
        assert after["st_flood"] == before["st_flood"] and after["mana"] >= before["mana"], (
            "water-only flood charged AP / incremented flood count", before, after)
        cart.snapshot("water-only")
        results.append({"action": "water only", "before": before, "after": after})
        result = {"result": "PASS", "rom_sha256": hashlib.sha256(rom.read_bytes()).hexdigest(), "actions": results}
        (out / "flood.json").write_text(json.dumps(result, indent=2) + "\n")
        print(result)
    finally:
        cart.lib.retro_unload_game()
        cart.lib.retro_deinit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("rom", "elf", "core", "out"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    play(*(getattr(args, key).resolve() for key in ("rom", "elf", "core", "out")))
