#!/usr/bin/env python3
"""Inspect authored walk routes and alter a bridge using native controls."""
import argparse
from pathlib import Path
from types import SimpleNamespace

from linked_smoke import A, B, DOWN, L, LEFT, R, RIGHT, SELECT, START, UP
from test_campaign_menu import expect_text
from test_editor_roundtrip import EditorEmulator, fixture
from test_scout_map_rom import map_pixels


def text_at(e, port, col, row, label, stage):
    p, _, h, pitch = e.last
    part = b"".join(p[y*pitch+port*480:y*pitch+port*480+480]*2 for y in range(h))
    expect_text(SimpleNamespace(last=(part,480,h,960), report={"checks":[]}), col,row,label,stage)


def open_editor(e, maps):
    e.tick(1)
    e.seed(maps)
    e.tick(850)
    e.press(A, released=180)
    e.press(DOWN)
    e.press(LEFT, released=180)
    e.press(B, released=80)
    e.press(SELECT, released=180)


def map_editor_menu(e, wait=28):
    e.press(START, released=wait)


def blueprint(e):
    for _ in range(3):
        e.press(UP)
    e.press(A, released=100)


def route(e):
    e.press(SELECT, R, released=18)


def stroke_case(a, rom=None, folder="stroke"):
    e = EditorEmulator((rom or a.rom).resolve(), a.core.resolve(), a.out.resolve() / folder)
    maps = [fixture(32,32), fixture(32,32)]
    try:
        open_editor(e,maps)
        e.press(B)              # berry under the initial cursor
        e.press(R)              # raise
        e.press(R)              # lower
        e.press(RIGHT)
        e.press(A)              # grass to sand, marking this cell during the old stroke
        e.press(L)
        e.press(L)              # berry paint
        e.press(LEFT)
        e.keys = [{A},{A}]
        e.tick(4)               # begin the new stroke on an ordinary brush
        e.keys = [{A,R},{A,R}]  # switch to raise without releasing the stroke
        e.tick(4)
        e.keys = [{A},{A}]
        e.tick(4)
        e.keys = [{A,RIGHT},{A,RIGHT}]
        e.tick(4)               # the prior stroke's mark must not block the raise
        e.keys = [set(),set()]
        e.tick(20)
        e.save_and_quit()
        e.verify(maps,"held A tool switch restored the grass")
    finally:
        e.lib.retro_unload_game()
        e.lib.retro_deinit()


def run(a):
    e = EditorEmulator(a.rom.resolve(), a.core.resolve(), a.out.resolve())
    maps = [fixture(32,96), fixture(32,96)]
    maps[1]["cells"][90*32+16] = ord("g")  # one bridge, straight east of home
    try:
        open_editor(e, maps)
        map_editor_menu(e)
        text_at(e,0,11,3,"NONE: GAME CUTS ONE","authored disconnected")
        text_at(e,1,11,3,"ANTS CAN WALK","authored bridge")
        text_at(e,1,25,3,"0108","exact nest distance")
        blueprint(e)
        e.press(R, released=20)
        text_at(e,0,16,0,"NO ROUTE HOME","isolated red")
        text_at(e,1,16,0,"HOME: 0108","reachable red")
        before = map_pixels(e)
        route(e)
        connected = map_pixels(e)
        assert connected[:len(connected)//2] == before[:len(before)//2]
        assert connected[len(connected)//2:] != before[len(before)//2:]
        text_at(e,0,1,18,"NO NEST ROUTE","overlay correctly empty")
        text_at(e,1,1,18,"SEL+R HIDE ROUTE","overlay shown")
        e.snapshot("bridge-vs-disconnected")
        route(e)
        assert map_pixels(e) == before
        e.press(L, released=15)
        text_at(e,0,16,0,"HOME: 0000","home distance zero")
        text_at(e,1,16,0,"HOME: 0000","home distance zero")
        e.press(A, released=80)  # commit home (x=4, y=90) in editor
        for __ in range(12):
            e.press(RIGHT)
        e.press(UP)              # x=16, y=89: water on both maps
        e.press(B)               # pick water
        e.press(DOWN)
        e.press(A)               # replace bridge, no-op on already wet p1
        map_editor_menu(e)
        text_at(e,1,11,3,"NONE: GAME CUTS ONE","actual edit invalidated cache")
        e.press(B, released=30)
        e.press(SELECT, L, released=30)  # undo
        map_editor_menu(e)
        text_at(e,1,25,3,"0108","undo restored route")
        e.press(B, released=30)
        e.press(SELECT, R, released=30)  # redo
        map_editor_menu(e)
        text_at(e,1,11,3,"NONE: GAME CUTS ONE","redo rechecked path")
        e.press(B, released=30)
        e.press(SELECT, L, released=30)
        e.save_and_quit()
        e.verify(maps, "exact saved blueprint terrain after undo")
        e.press(SELECT, released=180)
        map_editor_menu(e)
        text_at(e,1,25,3,"0108","route restored after real reopen")
    finally:
        e.lib.retro_unload_game()
        e.lib.retro_deinit()
    stroke_case(a)
    print("mGBA blueprint route: disconnected/bridge distances, exact overlay restoration, terrain edit, undo/redo, byte-identical SRAM, reopened route")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ("rom","core","out"):
        p.add_argument(name,type=Path)
    p.add_argument("--stroke-only",action="store_true")
    a=p.parse_args()
    if a.stroke_only:
        stroke_case(a)
        print("mGBA held-A tool-switch exact terrain PASS")
    else:
        run(a)
