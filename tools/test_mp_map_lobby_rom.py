#!/usr/bin/env python3
"""Exercise real 2 Players menus, same-ROM Serial I/O and exact authored terrain.

Requires the mGBA Splitscreen libretro core; no cheats or memory writes.
Use --guest-rom for a mixed revision link pairing, and omit --elf.
"""
import ctypes as C
from pathlib import Path
import argparse
import re
import os
import subprocess
from types import SimpleNamespace
from test_editor_roundtrip import EditorEmulator
from test_campaign_menu import expect_text
from linked_smoke import A, B, DOWN, LEFT, RIGHT, START, SELECT, UP
p = argparse.ArgumentParser(description="Native dual-mGBA lobby and authored-map checks")
for key in ("rom", "core", "out"):
    p.add_argument(key, type=Path)
p.add_argument("--elf", type=Path, help="Optional matching ELF for additional live-state assertions")
p.add_argument("--guest-rom", type=Path, help="Optional separate cartridge for port 2")
a = p.parse_args()
if a.elf and a.guest_rom:
    p.error("--elf symbols assume both cartridges are from the same build")
a.out.mkdir(parents=True, exist_ok=True)
e = EditorEmulator(a.rom.resolve(), a.core.resolve(), a.out.resolve(), a.guest_rom.resolve() if a.guest_rom else None)
l=e.lib
l.retro_serialize_size.restype=C.c_size_t
l.retro_serialize.argtypes=[C.c_void_p,C.c_size_t]
l.retro_serialize.restype=C.c_bool
def state():
    n=l.retro_serialize_size()
    b=C.create_string_buffer(n)
    assert n>0 and l.retro_serialize(b,n)
    return b.raw
def one(port,key,n=3,r=14):
    e.keys=[set(),set()];e.keys[port]=set(key);e.tick(n)
    e.keys=[set(),set()];e.tick(r)
def show(port,x,y,title):
    p,w,h,pitch=e.last
    duplicate=b''.join((p[j*pitch+port*480:j*pitch+port*480+480]*2) for j in range(h))
    expect_text(SimpleNamespace(last=(duplicate,480,h,960),report={'checks':[]}),x,y,title,'target screen')
source=(Path(__file__).resolve().parents[1]/'src/maps.h').read_text().split('{"THE SPIRAL"',1)[1].split('}',1)[0]
rows=re.findall(r'"([wsgfhYR]+)"',source)
assert len(rows)==32 and all(len(r)==32 for r in rows)
expected=[bytes('wsh'.find(c) if c in 'ws' else 3 if c=='h' else 2 for c in r) for r in rows]
# Dimensions, stride and position come from the same shipped build:
# the world is 32x32, hgt's maximum row stride is 128, not 32.
def scan(s):
    matches=[]
    for m in re.finditer(re.escape(expected[0]+bytes(96)+expected[1]),s):
        i=m.start()
        if all(s[i+y*128:i+y*128+32]==row for y,row in enumerate(expected)):
            matches.append(i)
    return matches
try:
    e.tick(850);e.press(DOWN);e.press(A,released=100);e.press(RIGHT);e.press(DOWN);e.press(RIGHT);e.press(DOWN)
    show(0, 8, 7, '1/11')
    one(0, [LEFT])
    show(0, 7, 7, '11/11')
    show(0, 14, 7, 'INFINITE')
    one(0, [RIGHT])
    one(0, [DOWN])
    one(0, [RIGHT], n=70)
    show(0, 14, 9, 'LARGE')
    one(0, [LEFT])
    one(0, [UP])
    one(0, [RIGHT], n=30, r=28)
    show(0, 14, 7, 'THE MOAT')
    show(0, 8, 7, '5/11')
    one(0, [DOWN])
    show(0, 14, 9, '32X32 FIXED')
    one(0, [RIGHT], n=70)
    show(0, 14, 9, '32X32 FIXED')
    one(0, [UP])
    for _ in range(4): one(0, [RIGHT])
    show(0, 14, 7, 'THE SPIRAL')
    show(0, 8, 7, '9/11')
    show(0, 3, 8, 'CLIMB TO THE RED QUEEN')
    show(0, 1, 16, 'BOTH PRESS START: P1 PICKS')
    show(1, 14, 7, 'MEADOW')

    assert not scan(state())
    e.snapshot('opposed-lobbies')
    one(0,[START],r=45);one(1,[START],r=1300)
    for port in range(2):
        ptr,n=e.memory(port)
        assert C.string_at(ptr+9302,1)[0]&1
    snapshot=state()
    e.snapshot("spiral-state")
    hits=scan(snapshot)
    print('serialized bytes',len(snapshot),'actual Spiral copies',hits,flush=True)
    assert len(hits)==2
    nests=[next((row.index(mark), y) for y,row in enumerate(rows) if mark in row) for mark in ('Y','R')]
    symbols = {}
    if a.elf:
        raw = subprocess.check_output([os.environ.get("ARM_NM", "arm-none-eabi-nm"), str(a.elf)], text=True)
        symbols = {key: int(addr, 16) for addr, _, key in
                   re.findall(r"^([0-9a-fA-F]+) (.) (\w+)$", raw, re.M)}
    def iwram(at):
        return at - (symbols["hgt"] - 0x02000000) - 0x8000
    def read_live(blob, at, symbol, count=1):
        offset = iwram(at) + symbols[symbol] - 0x03000000
        return blob[offset:offset + count]
    if symbols:
        for at in hits:
            assert read_live(snapshot, at, "nestx", 2) == bytes(x for x, y in nests)
            assert read_live(snapshot, at, "nesty", 2) == bytes(y for x, y in nests)
            assert read_live(snapshot, at, "mapt") == b"\x0a"
        print("Exact live nests on both", nests, flush=True)
    e.snapshot('spiral-two-linked-worlds')
    e.press(A,released=120)
    one(0,[SELECT,START],n=4,r=100)
    for port in range(2):
        ptr,n=e.memory(port)
        assert C.string_at(ptr+56,1)[0]&128
    one(0,[UP],n=70);one(1,[RIGHT],n=70)
    e.snapshot('independent-spiral-controls')
    one(1,[START],r=100)
    e.snapshot('exit-ant-eye')
    # The existing linked session stays active when the players return to map.
    after=state()
    if symbols:
        for at in hits:
            assert read_live(after, at, "mp_on") == b"\x02"
            assert read_live(after, at, "lk_err") == b"\x00"
    # From strategy MAP, START → up/left to Quit → confirm.
    one(0, [START], r=45)
    one(0, [UP], r=20)
    one(0, [LEFT], r=20)
    one(0, [A], r=20)
    show(0, 1, 19, 'QUIT THE GAME?')
    one(0, [A], r=140)
    show(0, 14, 7, 'THE SPIRAL')
    show(1, 14, 7, 'MEADOW')
    e.snapshot('returned-local-lobbies')

    # Local menu tests (no need to unlock the story to browse it).
    one(1, [UP]); one(1, [UP])
    for _ in range(3):
        one(1, [RIGHT])
    show(1, 14, 3, 'CO-OP CITY')
    one(1, [DOWN]); one(1, [DOWN])
    one(1, [RIGHT])
    show(1, 14, 7, 'RIVER')
    one(1, [A])
    show(1, 3, 7, 'SCENARIO')
    one(1, [RIGHT], n=65)
    show(1, 22, 7, '2')
    one(1, [A])
    show(1, 14, 7, 'RIVER')
    one(1, [UP]); one(1, [UP]); one(1, [LEFT])
    show(1, 14, 3, 'CO-OP EMPIRE')
    one(1, [DOWN]); one(1, [DOWN])
    one(1, [RIGHT])
    show(1, 14, 7, 'LAKES')
    one(1, [A])
    show(1, 14, 7, 'CHAPTER')
    one(1, [LEFT])
    show(1, 14, 7, 'LAKES')
    # The solo catalog and the 2 Players catalog remember independent choices.
    one(0, [B], r=85)
    one(0, [A], r=80)
    one(0, [DOWN], r=50)
    show(0, 6, 8, 'MEADOW')
    one(0, [B], r=85)
    one(0, [DOWN])
    one(0, [A], r=75)
    show(0, 14, 7, 'THE SPIRAL')
    print('PASS GBA lobby, shared Spiral, ANT EYE, separate lobby selections, free City and Empire', flush=True)

finally:
    l.retro_unload_game();l.retro_deinit()
