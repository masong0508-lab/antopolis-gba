# Free RAM, results screens and Empire homes hint (2026-12-19)

Revision: the commit that adds this file, on top of 6cc9095.

## RAM

| build (local clang) | free EWRAM | free IWRAM below 0x03007E00 |
|---|---|---|
| 6cc9095 | 2,108 bytes | 4,512 bytes |
| this change | 7,872 bytes | 8,540 bytes |

- `edit_battle` union: `MMHist` (9,604 bytes) shares with the battle ant
  arrays (12,000 bytes). `editor()` calls `mm_hist_clear(&ehist)` on entry
  (asserted by `tools/test_map_maker_wiring.py`); `battle()` resets
  `bcount`/`bn` and spawns every ant it reads. `editor()` is only called
  from the title screen.
- Logo `tabW0/tabW1/tabH0` and `mask` moved to EWRAM. Logo frames 40-800
  matched the old ROM pixel for pixel except one frame where the phase-2
  scan line was one pixel shorter (the slower EWRAM letter mask setup).

## Play

- Classic, co-op and versus results: `wait_keys(J_START | J_A)`; every
  results screen reads "PRESS A OR START".
- Empire: `HOMES FULL! BUILD CHAMBERS` when `pop >= popcap` on
  `(ecyc & 7) == 4`; seen in the emulator in an idle Story game.

## Checks

- `make test` passes.
- Local mGBA, clang ROM: linked Empire army dispatch, Map Maker round trip
  (normal and tall), editor nests, campaign menu, colony HUD, ANT EYE
  orbit and missions, and new-game presets pass.
- Long idle Empire (90,000 frames) and Classic runs: the idle Empire colony
  stays near 8 ants without building, so a large late-game colony was not
  reached by script. A pixel battle was not run in the emulator.
