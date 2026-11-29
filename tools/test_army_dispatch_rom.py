#!/usr/bin/env python3
"""Form and march a 20-warrior army on two linked GBA instances using only player input."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from linked_smoke import A, B, DOWN, LEFT, RIGHT, START, UP
from test_campaign_menu import expect_text
from test_editor_roundtrip import EditorEmulator
from test_eye_terrain import ReadOnlyState, Symbols


def run(rom, elf, core, out):
    out.mkdir(parents=True, exist_ok=True)
    symbols = Symbols(elf, rom)
    emu = EditorEmulator(rom, core, out)
    read = ReadOnlyState(emu, symbols)
    emu.report.update(elf_sha256=symbols.sha256, core_sha256=hashlib.sha256(core.read_bytes()).hexdigest())

    # After the lobby, only P1 supplies input; P2 must follow over the cable.
    def host(key):
        emu.keys = [{key}, set()]
        emu.tick(8)
        emu.keys = [set(), set()]
        emu.tick(24)

    def army(state):
        # EA slot 0: ten byte fields (x..foe), followed by four u16 troop counts.
        slots = read.array(state, "ea")
        assert len(slots) == 14 * 18
        x, y, _, _, _, team, alive, order, _, _, w, s, m, _ = struct.unpack_from("<10B4H", slots)
        return (x, y), team, alive, order, (w, s, m)

    def verify(stage, check):
        for port, state in enumerate(read.capture(), 1):
            assert read.value(state, "mp_on") == 2 and read.value(state, "mp_kind") == 1, stage
            assert not read.value(state, "lk_err"), f"P{port} lost link during {stage}"
            check(state)
            emu.report["checks"].append({"stage": stage, "port": port, "army": army(state)})

    try:
        emu.tick(850)
        # Enter the normal title unlock, then move from EMPIRE to 2 PLAYER.
        for key in (UP, UP, DOWN, DOWN, LEFT, RIGHT, LEFT, RIGHT, B, A, DOWN, LEFT, A):
            emu.press(key)
        emu.tick(100)
        for _ in range(3):
            emu.press(RIGHT)  # VERSUS > CLASSIC > DUAL VIEW (enables cable) > EMPIRE
        expect_text(emu, 14, 3, "CO-OP EMPIRE", "selected_link_empire")
        expect_text(emu, 14, 5, "LINK CABLE", "selected_cable")
        emu.press(START, released=1300)
        emu.press(A, released=120)  # dismiss the generated-world loading card
        state = read.capture()[0]
        nest = read.array(state, "nestx")[0], read.array(state, "nesty")[0]

        def ready(state):
            assert read.value(state, "gw") == 20 and not army(state)[2]
        verify("initial guards", ready)
        host(DOWN)
        host(DOWN)  # host cursor begins two tiles north of the nest
        host(A)
        expect_text(emu, 3, 9, "FORM AN ARMY", "nest_panel")
        host(A)

        def formed(state):
            assert army(state) == (nest, 0, 1, 0, (20, 0, 0)), army(state)
            assert read.value(state, "gw") == 0
        verify("formed on nest", formed)
        host(A)
        expect_text(emu, 3, 11, "OPEN THE BUILD MENU", "building_controls")
        expect_text(emu, 3, 13, "ARMY ORDERS", "occupied_nest_orders")
        emu.snapshot("01_occupied_nest")
        host(DOWN)
        host(DOWN)
        host(A)
        expect_text(emu, 3, 9, "MARCH: PICK A PLACE", "army_orders")
        emu.snapshot("02_army_orders")
        host(A)

        def selecting(state):
            formed(state)
            # pst[0] holds P1's destination guard even on the guest cartridge.
            assert read.array(state, "pst")[3:5] == bytes((1, 0))
        verify("host selects march for slot 0", selecting)

        # Choose a reachable adjacent cell from the actual generated terrain.
        x, y = nest
        terrain = read.array(state, "hgt")
        width, height = read.value(state, "mw"), read.value(state, "mh")
        def move_cursor(start, end):
            dx, dy = end[0] - start[0], end[1] - start[1]
            for _ in range(abs(dx)):
                host(RIGHT if dx > 0 else LEFT)
            for _ in range(abs(dy)):
                host(DOWN if dy > 0 else UP)

        water = min(((xx, yy) for yy in range(height) for xx in range(width)
                     if terrain[yy * 128 + xx] == 0),
                    key=lambda tile: abs(tile[0] - x) + abs(tile[1] - y))
        move_cursor(nest, water)
        before = read.capture()
        for st in before:
            assert tuple(read.array(st, "pst")[:2]) == water
        host(A)
        expect_text(emu, 0, 19, "CHOOSE DRY GROUND", "water denial on both screens")
        for port, st in enumerate(read.capture()):
            selecting(st)
            assert read.array(st, "efld") == read.array(before[port], "efld")
        verify("water refused, retry open with all 20 warriors", selecting)
        emu.snapshot("03_water_refused")
        move_cursor(water, nest)
        for dx, dy, key in ((1,0,RIGHT), (0,1,DOWN), (-1,0,LEFT), (0,-1,UP)):
            dest = x + dx, y + dy
            if 0 <= dest[0] < width and 0 <= dest[1] < height:
                h = terrain[dest[1] * 128 + dest[0]]
                if h and abs(h - terrain[y * 128 + x]) <= 1:
                    break
        else:
            raise AssertionError(f"no reachable tile adjacent to {nest}")
        host(key)
        host(A)
        emu.tick(150)

        def arrived(state):
            assert read.array(state, "pst")[3] == 0
            assert army(state) == (dest, 0, 1, 0, (20, 0, 0)), army(state)
            assert read.value(state, "gw") == 0
        verify("both armies reached destination and hold", arrived)
        emu.snapshot("04_march_complete")
        emu.report.update(passed=True, home=nest, water=water, destination=dest)
        print(f"Linked Empire dispatch PASS: rejected water {water}; 20 warriors marched from {nest} to {dest} on both consoles")
    except Exception as exc:
        emu.report.update(passed=False, error=str(exc))
        if emu.last:
            emu.snapshot("failure")
        raise
    finally:
        emu.report["frames"] = emu.frame
        (out / "report.json").write_text(json.dumps(emu.report, indent=2) + "\n")
        emu.lib.retro_unload_game()
        emu.lib.retro_deinit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("core", type=Path)
    parser.add_argument("--elf", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("build/army-dispatch"))
    args = parser.parse_args()
    run(args.rom.resolve(), args.elf.resolve(), args.core.resolve(), args.out.resolve())
