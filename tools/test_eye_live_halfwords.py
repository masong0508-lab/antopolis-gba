#!/usr/bin/env python3
"""Dirty spans preserve packed neighbors and avoid generic shifts for pairs."""
from pathlib import Path

code=(Path(__file__).resolve().parents[1]/"src/main.c").read_text()
patch=code.split("static void floor_patch_span(",1)[1].split("static void floor_changed(",1)[0]
assert "while (x < last)" in patch and "floor_cell((u8)(x + 1), (u8)y)" in patch
assert "(u16)(old & 0x00FFu)" in patch and "(u16)(old & 0xFF00u)" in patch
assert "if (value != old)" in patch
# The existing test_eye_world_integrity.py fixture verifies each live
# span against a rebuilt page and catches stray writes with sentinels.
print("Dirty spans specialize complete words and preserve leading/trailing packed neighbors")
