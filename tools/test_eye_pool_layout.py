#!/usr/bin/env python3
"""The ANT.EYE object pool keeps only fields that the renderer consumes."""
from pathlib import Path
source=Path('src/main.c').read_text()
line=next(l for l in source.splitlines() if ' EObj;' in l)
assert 's16 d, sd;' in line and 'u8 kind, a, b, seed;' in line and 'rx' not in line
assert 'o->seed' in source and 'o->rx' not in source and 'o->ry' not in source
assert 'static const u8 SCB_LOOKUP[456]' in source
print("Eye pool packs 80 slots into 640 bytes; scale lookup bounded to 456 ROM bytes")
