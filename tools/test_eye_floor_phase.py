#!/usr/bin/env python3
"""The packed affine row phase must equal the old world-anchored expression."""
from pathlib import Path
import re

source = (Path(__file__).resolve().parents[1] / "src/main.c").read_text()
match = re.search(r"eye_phase_rows\[16\] = \{([^}]+)\}", source)
assert match, "packed material row table is missing"
words = [int(x, 16) for x in re.findall(r"0x[\da-fA-F]+", match[1])]
assert len(words) == 16
floor = source.split("static void floor_map(", 1)[1].split("// Patch a span", 1)[0]
assert "eye_phase_rows[wy & 15u]" in floor and "phase & 3u" in floor
assert "(phase >> 2) | (phase << 30)" in floor
for y in range(-64, 256):
    row = words[y & 15]
    for x in range(-64, 256):
        ux, uy = x & 255, y & 255
        old = (ux * 7 + uy * 13 + ((ux * uy) >> 2)) & 3
        assert ((row >> ((x & 15) * 2)) & 3) == old, (x, y)
print("Packed floor phase matches old rule for 102,400 coordinates including wrapped edges")
outside = floor.split("if (wy >= H)", 1)[1].split("continue;", 1)[0]
assert "x < 8" in outside and "phase >>= 4" in outside
for destination in ("x", "x + 8", "x + 16", "x + 24"):
    assert f"dst[{destination}] = tiles;" in outside
# Every pair preserves the old out-of-map material (phase 3 aliases phase 0).
mod3 = (0, 1, 2, 0)
for word in words:
    for shift in range(0, 32, 2):
        phase = ((word >> shift) | (word << ((32 - shift) & 31))) & 0xffffffff
        output = []
        for i in range(8):
            output.extend((mod3[phase & 3], mod3[(phase >> 2) & 3]))
            phase >>= 4
        output *= 4
        assert output == [mod3[(word >> ((shift + i*2) & 31)) & 3] for i in range(64)]
print("All 256 packed outside rows reproduce 64 unchanged meadow materials each")
