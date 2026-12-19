#!/usr/bin/env python3
"""Classical colony and Map Maker intel through native controls/rendered tiles."""
import argparse
from pathlib import Path

from linked_smoke import A, B, DOWN, L, LEFT, R, SELECT, START, UP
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
        expect_text(e, 15, 15, "FOOD PATCH", "author'd berry recognized in 32x96")
        coords(e, "07", "89", "initial one-based editor cell")
        e.press(R, released=20)
        coords(e, "28", "06", "editor red coordinates")
        e.press(L, released=20)
        coords(e, "05", "91", "editor home coordinates")
        e.press(SELECT, released=20)
        coords(e, "07", "89", "return to original editor cursor")
        e.snapshot("rectangular-map-scout")
        e.press(B, released=80)
        e.save_and_quit()
        e.verify(authored, "scout-map didn't alter authored map")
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
    print("mGBA scout map passed: shortcuts, coordinates, jump, restore, A commit and both cancel paths")


if __name__ == "__main__":
    main()
