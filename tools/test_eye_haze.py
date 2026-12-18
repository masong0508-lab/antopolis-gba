#!/usr/bin/env python3
"""ANT EYE distance haze: far sprites use hazed copies of their palette banks.

Checks the production wiring in src/main.c:
- the hazed banks are built every time the sky is built (all ANT EYE entry points call sky_init),
- they live in OBJ banks that nothing else in the game writes or draws with,
- ants, queens, nests, berries, plants and shadows are hazed; the jaws and effects are not,
- the colour mix moves every sky (day, sunset, night) toward its horizon and stays in range.
"""
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
src = {p.name: p.read_text() for p in (root / "src").glob("*.c")}
main = src["main.c"]

banks = [int(b) for b in re.search(r"EHZB\[2\]\[3\] = \{\{(\d+), (\d+), (\d+)\}, \{(\d+), (\d+), (\d+)\}\}", main).groups()]
assert len(set(banks)) == 6, banks
used = {0, 1, 2, 3, 4, 5, 6, 7, 8, 10}      # ants, cursors, effects, white, scenery, empire rivals, all-black title cards
assert not used & set(banks), banks

# Nothing else writes those banks.
for name, text in src.items():
    for m in re.finditer(r"OBJPAL\[(\d+) \* 16", text):
        assert int(m.group(1)) not in banks, (name, m.group(0))
    for m in re.finditer(r"OBJPAL\[(\d+)\]", text):
        assert int(m.group(1)) // 16 not in banks or "eye_haze_pal" in text, (name, m.group(0))

sky = main.split("static void sky_init(void) {", 1)[1].split("\n}\n", 1)[0]
assert "eye_haze_pal();" in sky, "haze banks must follow the chosen sky"
for name in ("chase.c", "mp.c"):
    assert "sky_init();" in src[name], name
assert "sky_init(); pano_init();" in main

render = main.split("static void eye_render(", 1)[1].split("static void eye_scene(", 1)[0]
assert "u8 hl = (u8)(d >= 11 * 256 ? 2 : d >= 7 * 256 ? 1 : 0);" in render
loop = render.split("for (j = 0; j < eon && eslot < 128u; j++) {", 1)[1]
calls = re.findall(r"espr\([^;]*\);", loop)
assert len(calls) == 8, len(calls)
for c in calls:
    if "o->a, 3, 0, m" in c:            # effects (case 7) keep their own colours
        continue
    assert "ehz(" in c, c
jaws = render.split("first-person overlay", 1)[1].split("for (j = 0;", 1)[0]
assert "ehz(" not in jaws

# The colour mix, as eye_haze_pal does it, for each sky.
TOP = [(7, 13, 27), (10, 6, 16), (1, 1, 5)]
HOR = [(23, 25, 31), (31, 18, 10), (5, 7, 14)]
MIX = [int(x) for x in re.search(r"MIX\[2\] = \{(\d+), (\d+)\}", main).groups()]
assert 0 < MIX[0] < MIX[1] < 16
def mix(c, h, k):
    return int(c + (h - c) * k / 16)        # C division truncates toward zero, like int()
for hor in HOR:
    for col in [(0, 0, 0), (31, 31, 31), (4, 20, 6), (28, 4, 4)]:
        prev = col
        for k in MIX:
            out = tuple(mix(c, h, k) for c, h in zip(col, hor))
            assert all(0 <= v <= 31 for v in out), out
            assert all(abs(h - o) <= abs(h - p) for h, o, p in zip(hor, out, prev)), (col, hor, out)
            prev = out
print("ANT EYE haze PASS: banks", banks, "free, built with every sky, 7 sprite kinds hazed, jaws and effects untouched")
