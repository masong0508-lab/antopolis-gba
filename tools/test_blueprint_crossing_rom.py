#!/usr/bin/env python3
"""Use the real Map Maker to find and then manually build a crossing."""
import argparse
from pathlib import Path

from linked_smoke import A, B, L, R, SELECT
from test_blueprint_route_rom import blueprint, map_editor_menu, open_editor, text_at
from test_editor_roundtrip import EditorEmulator, fixture
from test_scout_map_rom import map_pixels


def p1(e,*buttons,released=16):
    e.keys=[set(buttons),set()]
    e.tick(4)
    e.keys=[set(),set()]
    e.tick(released)


def run(a, thick=False):
    e=EditorEmulator(a.rom.resolve(),a.core.resolve(),a.out/("wide-river" if thick else "crossing"))
    maps=[fixture(32,96),fixture(32,96)]
    if thick:
        for y in range(96):
            maps[0]["cells"][y*32+17]=ord("w")
    maps[1]["cells"][90*32+16]=ord("g")
    try:
        open_editor(e,maps)
        map_editor_menu(e)
        blueprint(e)
        text_at(e,0,20,17,"SEL+L FIX","discoverable crossing search")
        e.press(SELECT,L,released=100)
        text_at(e,1,1,17,"ROUTE MIDPOINT","connected route midpoint")
        text_at(e,1,16,0,"HOME: 0054","midpoint is half the shortest route")
        if thick:
            text_at(e,0,1,17,"NO ONE CELL FIX","two-cell barrier not claimed as solved")
            e.snapshot("wide-river-vs-midpoint")
            e.press(B)
        else:
            text_at(e,0,1,17,"RAISE TO SAND","real bridge prescription")
            text_at(e,0,6,15,"17","first minimum route column")
            text_at(e,0,9,15,"06","row-major tie chooses shortest earliest crossing")
            text_at(e,0,15,15,"WATER","proposal has not painted water")
            text_at(e,0,15,0,"IF BUILT: 0108","projected shortest route length")
            text_at(e,0,1,18,"SEL+R HIDE PLAN","preview legend")
            planned = map_pixels(e)
            p1(e,SELECT,R,released=100)
            text_at(e,0,1,18,"SEL+R SHOW PLAN","preview hidden independently")
            plain = map_pixels(e)
            assert planned[:len(planned)//2] != plain[:len(plain)//2]
            assert planned[len(planned)//2:] == plain[len(plain)//2:]
            e.snapshot("plan-hidden-vs-midpoint")
            p1(e,SELECT,R,released=100)
            assert map_pixels(e) == planned
            e.snapshot("crossing-vs-midpoint")
            e.press(B)  # cancel a suggestion; reopen should choose same location
            map_editor_menu(e)
            blueprint(e)
            e.press(SELECT,L,released=100)
            text_at(e,0,6,15,"17","repeat same proposal")
            text_at(e,0,15,15,"WATER","still read-only after menu reopen")
            e.press(A,released=80)  # move each editor cursor; does not paint
            p1(e,B)     # pick actual water under the suggested cursor
            p1(e,R)     # water -> sand tool
            p1(e,A)     # citizen's explicit edit builds indicated ford
            maps[0]["cells"][5*32+16]=ord("s")
            map_editor_menu(e)
            text_at(e,0,11,3,"ANTS CAN WALK","manual ford connected both nests")
            text_at(e,0,25,3,"0108","shortest repaired route length")
            e.press(B)
        e.save_and_quit()
        e.verify(maps,"crossing navigator preserved all other authored cells")
    finally:
        e.lib.retro_unload_game()
        e.lib.retro_deinit()


def cliff_case(a):
    e=EditorEmulator(a.rom.resolve(),a.core.resolve(),a.out/"cliff")
    maps=[fixture(32,32),fixture(32,32)]
    for n,m in enumerate(maps):
        left,right=(b"h",b"s") if n==0 else (b"s",b"h")
        m["cells"][:]=(left*16+right*16)*32
        m["cells"][26*32+4]=ord("Y")
        m["cells"][5*32+27]=ord("R")
    try:
        open_editor(e,maps)
        map_editor_menu(e)
        blueprint(e)
        e.press(SELECT,L,released=100)
        text_at(e,0,1,17,"LOWER TO GRASS","gentle ramp by lowering left cliff")
        text_at(e,1,1,17,"RAISE TO GRASS","gentle ramp by raising left slope")
        e.snapshot("lower-and-raise-ramp")
        e.press(A,released=80)
        e.press(B)
        e.keys=[{L},{R}]
        e.tick(4)
        e.keys=[set(),set()]
        e.tick(16)
        e.press(A)
        map_editor_menu(e)
        text_at(e,0,25,3,"0044","manually lowered cliff opens route")
        text_at(e,1,25,3,"0044","manually raised slope opens route")
        e.press(B)
        for m in maps:
            m["cells"][5*32+15]=ord("g")
        e.save_and_quit()
        e.verify(maps,"cliff navigator preserved all other authored cells")
    finally:
        e.lib.retro_unload_game()
        e.lib.retro_deinit()


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("rom","core","out"):
        p.add_argument(name,type=Path)
    args=p.parse_args()
    run(args)
    run(args, True)
    cliff_case(args)
    print("mGBA Blueprint crossings PASS: midpoint, read-only plan overlay/toggle, manual ford/ramp, impossible case, exact saved bytes")
