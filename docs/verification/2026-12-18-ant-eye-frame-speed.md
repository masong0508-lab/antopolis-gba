# ANT EYE frame speed (2026-12-18)

Revision: the commit that adds this file, on top of f425990.

## What changed

- `eye_scan_cells` (IWRAM): berry and scenery scan with incremental
  cell depth/side and the conservative `eye_cell_in_view` cull.
- `eo_add` (IWRAM) with `eod`/`eok` shadow arrays for the sorted insert.
- `oam_flush` copies the OAM shadow by DMA3 (written as IO16 halves so
  host-compiled tests need no raw addresses).
- Sprite emission uses `eye_div` from the generated reciprocal table
  for `251658 / d`, `192 * sd / d` and both ground-line divisions.

## Checks

- `make test` passes, including the new `test_eye_cull`,
  `test_eye_recip` (30,250,463 divisions exact) and a check that
  `src/eye_recip.h` matches its generator.
- Local mGBA (splitscreen libretro core built from source) with a
  clang-built ROM passed: army dispatch, new-game presets, Map Maker
  round trip (normal and tall), editor nests, ANT EYE missions,
  colony HUD and campaign menu.
- `test_eye_terrain` passed every terrain and floor check (396), but
  its random pilot-flood coverage did not trigger in four schedules on
  the clang ROM. The start seed comes from the title's scanline timing,
  so it differs by compiler build; the previous clang ROM got a flood
  in its first schedule. CI (gcc) is the reference.
- `linked_smoke` chase fails on clang ROMs at both the old baseline and
  this tree; CI with gcc is the reference. `test_eye_orbit_rom` failed on
  the old clang ROM and now passes locally, since ANT EYE keeps up.
- CI first failed `test_eye_orbit_rom`: a Select tap from the last worker
  correctly moves to the queen's view, which the test did not expect.
  The test now steps past the queen. CI run 50384559281 (d6facf1) passed
  every job; the gcc ROM leaves 5452 bytes of IWRAM below the stack.

## Measurements (emulator only)

Timer 2 at prescaler 64 (4389 ticks per frame), local profiling build,
solo ANT EYE, mixed walking for 6000 frames:

| build | ticks per loop | loops per frame |
|---|---|---|
| f425990 | 3748 | 0.77 |
| this change | 1711 | 1.00 |

Sprite emission alone went from about 950 to 270 ticks. These are
emulator numbers from a clang build. No hardware FPS was measured.
