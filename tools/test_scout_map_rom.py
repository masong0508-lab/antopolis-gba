#!/usr/bin/env python3
"""Classical colony and Map Maker intel through native controls/rendered tiles."""
import argparse
from pathlib import Path

from linked_smoke import A, B, DOWN, L, LEFT, R, RIGHT, SELECT, START, UP
from test_campaign_menu import expect_text
from test_editor_roundtrip import EditorEmulator, fixture


def enter_map(e):
    e.press(START, released=35)
    e.press(DOWN)
    e.press(LEFT)
    e.press(A, released=100)


def coords(e, x, y, stage):
    expect_text(e, 6, 15, x, stage + " X")
    expect_text(e, 9, 15, y, stage + " Y")


def map_pixels(e):
    pixels, _, _, pitch = e.last
    chunks = []
    for port in range(2):
        x = port * 240 + 72
        chunks.extend(pixels[pitch * y + x*2:pitch * y + (x+96)*2] for y in range(16, 112))
    return b"".join(chunks)


def editor_case(a):
    e = EditorEmulator(a.rom.resolve(), a.core.resolve(), a.out.resolve() / "editor")
    authored = [fixture(32, 96), fixture(32, 96)]
    try:
        e.tick(1)
        e.seed(authored)
        e.tick(850)
        e.press(A, released=180)
        e.press(DOWN)
        e.press(LEFT, released=180)
        e.press(B, released=80)
        e.press(SELECT, released=180)
        e.press(START, released=35)
        for _ in range(3):
            e.press(UP)
        e.press(A, released=100)
        expect_text(e, 15, 15, "FOOD PATCH", "authored berry recognized in 32x96")
        coords(e, "07", "89", "initial one-based editor cell")
        e.press(R, released=20)
        coords(e, "28", "06", "editor red coordinates")
        e.press(L, released=20)
        coords(e, "05", "91", "editor home coordinates")
        e.press(SELECT, released=20)
        coords(e, "07", "89", "return to original editor cursor")
        expect_text(e, 1, 17, "MAP MAKER TERRAIN", "editor instructions")
        expect_text(e, 7, 14, "UP DOWN LEFT RIGHT", "walkable berry")
        for _ in range(9):
            e.press(RIGHT)
        coords(e, "16", "89", "left bank coordinates")
        expect_text(e, 7, 14, "UP DOWN LEFT      ", "water blocks right")
        e.press(RIGHT)
        expect_text(e, 15, 15, "WATER", "water cell")
        expect_text(e, 7, 14, "BLOCKED", "water blocks every move")
        e.press(SELECT)
        coords(e, "07", "89", "return after checking bank")
        e.snapshot("rectangular-map-scout")
        e.keys = [{UP}, {UP}]
        e.tick(220)
        e.keys = [set(), set()]
        e.tick(15)
        coords(e, "07", "01", "stop at map edge")
        expect_text(e, 7, 14, "DOWN LEFT RIGHT", "map edge blocks up")
        e.press(DOWN)
        e.press(DOWN)
        expect_text(e, 15, 15, "SAND", "sand ledge")
        expect_text(e, 7, 14, "UP LEFT RIGHT     ", "two levels up is not passable")
        e.press(DOWN)
        expect_text(e, 15, 15, "HILL", "hill ledge")
        expect_text(e, 7, 14, "DOWN LEFT RIGHT", "two levels down is not passable")
        e.press(B, released=80)
        e.save_and_quit()
        e.verify(authored, "scout-map didn't alter authored map")
    finally:
        e.lib.retro_unload_game()
        e.lib.retro_deinit()


def edge_case(a):
    e = EditorEmulator(a.rom.resolve(), a.core.resolve(), a.out.resolve() / "edge")
    maps = [fixture(32, 56), fixture(56, 32)]
    edges = [(31, 20), (20, 31)]
    for m, (x, y) in zip(maps, edges):
        m["cells"][y * m["width"] + x] = ord("f")

    def map_cell(port, x, y):
        m = maps[port]
        side = max(m["width"], m["height"])
        def first_pixel(cell, length):
            padded = (96 - length * 96 // side) // 2
            return padded + (cell * 96 + side - 1) // side
        px = 72 + port * 240 + first_pixel(x, m["width"])
        py = 16 + first_pixel(y, m["height"])
        frame, _, _, pitch = e.last
        return frame[py*pitch+px*2:py*pitch+px*2+2]

    try:
        e.tick(1)
        e.seed(maps)
        e.tick(850)
        e.press(A, released=180)
        e.press(DOWN)
        e.press(LEFT, released=180)
        e.press(B, released=80)
        e.press(SELECT, released=180)
        e.press(START, released=35)
        for _ in range(3):
            e.press(UP)
        e.press(A, released=100)
        for port, (x, y) in enumerate(edges):
            berry = map_cell(port, 4, 8)
            grass = map_cell(port, 4, 16)
            assert berry != grass and map_cell(port, x, y) == berry, (
                f"Player {port+1}: the fractional edge must show the authored berry"
            )
        e.snapshot("east-and-south-edge-berries")
    finally:
        e.lib.retro_unload_game()
        e.lib.retro_deinit()


def main():
    p = argparse.ArgumentParser()
    for name in ("rom", "core", "out"):
        p.add_argument(name, type=Path)
    a = p.parse_args()
    e = EditorEmulator(a.rom.resolve(), a.core.resolve(), a.out.resolve())
    try:
        e.tick(850)
        e.press(A, released=100)
        e.press(START, released=1200)
        e.press(A, released=150)  # dismiss the loading facts/intro if present
        e.press(START, released=90)  # dismiss the opening colony briefing
        enter_map(e)
        e.snapshot("classic-map-open")
        expect_text(e, 1, 0, "THE WHOLE MAP", "map opened")
        expect_text(e, 1, 16, "L HOME", "shortcut guide")
        expect_text(e, 1, 17, "SEL+R TERRAIN ONLY", "layer toggle shown")
        ants = map_pixels(e)
        e.press(SELECT, R, released=12)
        expect_text(e, 1, 17, "SEL+R SHOW ANTS", "terrain layer")
        terrain = map_pixels(e)
        assert terrain != ants, "terrain layer must hide actual ant dots"
        e.snapshot("classic-terrain-layer")
        # Real controller input can hold SELECT before hitting R. It should
        # toggle exactly once, not move the cursor on SELECT-up.
        e.keys = [{SELECT}, {SELECT}]
        e.tick(5)
        e.keys = [{SELECT, R}, {SELECT, R}]
        e.tick(24)
        e.keys = [set(), set()]
        e.tick(12)
        expect_text(e, 1, 17, "SEL+R TERRAIN ONLY", "ants restored")
        assert map_pixels(e) == ants, "toggling twice must restore exact preview pixels"
        e.press(R, released=12)
        expect_text(e, 15, 15, "RED NEST", "red landmark/readout")
        e.press(LEFT, released=12)
        expect_text(e, 1, 15, "CELL", "cell coordinates")
        e.press(L, released=12)
        expect_text(e, 15, 15, "HOME NEST", "home landmark/readout")
        e.snapshot("classic-map-home")
        e.press(A, released=80)
        enter_map(e)
        expect_text(e, 15, 15, "HOME NEST", "A committed cursor")
        e.press(R, released=12)
        e.press(SELECT, released=12)
        expect_text(e, 15, 15, "HOME NEST", "original position shortcut")
        e.press(R, released=12)
        e.press(B, released=80)
        enter_map(e)
        expect_text(e, 15, 15, "HOME NEST", "B cancelled red preview")
        e.press(R, released=12)
        e.press(START, released=80)
        enter_map(e)
        expect_text(e, 15, 15, "HOME NEST", "START cancelled red preview")
    finally:
        e.lib.retro_unload_game()
        e.lib.retro_deinit()
    editor_case(a)
    edge_case(a)
    print("mGBA scout map passed: layer pixel round-trip, local slopes/water/bounds, coordinates, jump, restore, A commit and cancel paths")


if __name__ == "__main__":
    main()
