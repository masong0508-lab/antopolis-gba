# ANT EYE reach and mode speed check (2026-12-18)

Revision: the commit that adds this file, on top of c634462.

## What changed

- `EYE_SCAN_R` (16) in `src/eye_cull.h` sets the berry/scenery search
  square in `eye_scan_cells`; it was a fixed 10. Ants, nests and effects
  already reached 16 squares (eo_add's depth limit).
- Four-cell runs are skipped by `eye_run_in_view` (slack 184 + 388);
  the brute-force test checks every run start, angle and camera offset
  and fails if a skipped run holds a cell that `eye_cell_in_view` keeps.
- Berry scan reads `food` one word at a time (`hgt`/`food`/`ph` are now
  word aligned); scenery tests run cull, thinning, then memory reads.
  All are pure filters, so the chosen objects are the same set.

## Checks

- `make test` passes (`test_eye_cull`: 6,690,816 cells and every run start).
- Local mGBA, clang ROM: orbit ROM, ANT EYE missions, colony HUD, Map Maker
  round trip and new-game presets pass. `test_eye_terrain` passed all 396
  terrain checks; its random pilot-flood coverage again did not trigger on
  the clang seed (see 2026-12-18-ant-eye-frame-speed.md).
- Objects beyond 10 squares in one scene: up to 18 berries/scenery now,
  0 to 9 before.

## City flood redraw

`flood_any` and the flood's end called `win_all()` (1024 cells). They now
call `flood_redraw()`, which redraws the box around the flooded cells plus
two cells. In the emulator, with the same seed on both ROMs, BG0 and BG2
map memory after the flood started and after it ended were identical to
the old full redraw (0 differing entries).

## Measurements (emulator only, local clang build)

| scene | result |
|---|---|
| ANT EYE mixed walk, 6000 frames | 0.997 loops/frame, 2124 timer ticks/loop of 4389 |
| Empire story chapter 1, 3000 frames idle and panning | 1 lag frame |
| City scenario, 3000 frames | 1 dropped frame per month report |
| City flood (scenario 5, month 12) | pause 8 -> 2 frames at the start, 5 -> 2 at the end |

No hardware FPS was measured.
