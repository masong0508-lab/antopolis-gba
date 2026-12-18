# Map Maker toolbox and ANT EYE distance haze — GBA

Baseline: `1632152` ("Add ANT.EYE orbit camera and terrain batch repaint").

Scope: the title-screen Map Maker (editor only) and ANT EYE sprite palettes. No simulation rule, RNG use during play,
save format, mission, or link packet change, so the link build identifier stays as it is. NEW LAND uses the
game's random numbers only inside the editor; play still reseeds as before.

Memory: the UNDO / REDO pool is 9,600 bytes of EWRAM (`ehist`); IWRAM grows by 8 bytes. A local clang
link (not the release toolchain) placed EWRAM at 260,036 of 262,144 bytes, so about 2 KB stays free.
Fill, the RAISE/LOWER once-per-stroke mask and NEW LAND reuse the existing `gen_scratch` union, which is idle in the editor.

Checks run before publishing:
- `make test`, including the new `tools/test_map_maker.c` (native, `-Werror -pedantic`),
  `tools/test_map_maker_wiring.py` and `tools/test_eye_haze.py`.
- The existing `tools/test_editor_menu_cache.py` source checks still hold (menu summary cached, recount only on open/resize/clear).
- Local clang ARM compile of the cartridge: no new compiler warnings against the baseline.
- CI builds the ROM with devkitARM and runs the mGBA editor round-trip, nest-resize and ANT EYE screenshot tests.

Limitations: no real-hardware run and no FPS measurement. The haze steps (7 and 11 cells, 5/16 and 8/16 of the
horizon colour) were matched to the floor fog formula, not judged on a GBA screen. The new menu screens and the
mirror ghost cursors were not covered by an emulator screenshot test.
