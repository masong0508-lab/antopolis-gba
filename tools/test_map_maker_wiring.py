#!/usr/bin/env python3
"""Map Maker wiring in src/main.c: the emulator tests' button paths stay valid and every
map change is saved for UNDO first."""
import re
from pathlib import Path

code = (Path(__file__).resolve().parents[1] / "src/main.c").read_text()
tools = re.search(r'ETN\[ET_N\] = \{([^}]*)\}', code).group(1)
items = re.search(r'EITEM\[EM_N\] = \{([^}]*)\}', code).group(1)
tools = re.findall(r'"([^"]*)"', tools)
items = re.findall(r'"([^"]*)"', items)
# test_editor_roundtrip.py and test_editor_nest_resize.py press these by position.
assert tools[:5] == ["WATER", "SAND", "GRASS", "HILL", "BERRIES"], tools
assert items[:6] == ["KEEP EDITING", "SAVE AND PLAY", "SAVE AND QUIT", "WIDTH", "HEIGHT", "CLEAR TO GRASS"], items
assert items[-1] == "QUIT WITHOUT SAVING"
assert f"#define ET_N {len(tools)}" in code and f"#define EM_N {len(items)}" in code
assert tools.index("YOUR NEST") == 7 and "#define ET_NEST 7" in code
# map_maker.h op codes match the tool order.
mm = (Path(__file__).resolve().parents[1] / "src/map_maker.h").read_text()
for i, name in enumerate(["WATER", "SAND", "GRASS", "HILL", "BERRY", "RAISE", "LOWER"]):
    assert f"#define MM_{name} {i}u" in mm, name

menu = code.split("static u8 ed_menu(", 1)[1].split("static void ed_help(", 1)[0]
assert "ed_snap(); ed_resize(" in menu
assert "ed_snap(); for (y = 0; y < H; y++)" in menu          # CLEAR TO GRASS
assert "ed_snap(); ed_new_land(eland);" in menu
assert "else if (sel == 11) { conf = 1;" in menu
editor = code.split("static u8 editor(void)", 1)[1].split("#include \"extras.c\"", 1)[0]
assert "mm_hist_clear(&ehist);" in editor
assert "if (k & J_SEL) {" in editor and "ed_hist(redo)" in editor
assert "if (p & J_A) { ed_stroke();" in editor
cell = code.split("static u8 ed_cell(", 1)[1].split("static void ed_put(", 1)[0]
assert "if (epend) {" in cell and "ed_snap();" in cell        # first real change of a stroke saves first
paint = code.split("static void ed_paint(void)", 1)[1].split("static void ed_pick(", 1)[0]
assert "if (epend) ed_snap();" in paint                       # nest moves too
assert "EWRAM static union { MMHist hist; struct { BAnt ants[BMAX]; u16 alive[2][BMAX / 2]; } battle; } edit_battle;" in code
assert "#define ehist (edit_battle.hist)" in code
# The shared block is only safe because the editor starts every visit with a clean history.
assert editor.index("mm_hist_clear(&ehist);") < editor.index("for (;;)") if "for (;;)" in editor else True
print("Map Maker wiring PASS: emulator test paths kept, every edit saved for UNDO first")
