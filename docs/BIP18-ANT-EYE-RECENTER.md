# BIP 18: ANT.EYE floor-page recentering

The 64×64 live affine floor page no longer recomputes its decorative
material phase by multiplying both coordinates per cell. Each of the
16 immutable phase words holds a full repeating 16-tile pattern. The
row begins by rotating to the actual world x position, then advances by
two bits each cell. The table is 64 ROM bytes; negative edge coordinates
keep the original wrapping. Full rows outside the map write two meadow
tiles at a time; live rows still consult the current terrain, shoreline
and nest state and use sequential halfword VRAM writes. Controls, world
state, flora choices, saves and link protocol remain unchanged.

Measured with the production IWRAM floor builder, normal ROM waitstate
setting and emulated guest timers in mGBA, with display forced blank
to isolate the rebuild. Equal results on both emulated consoles:

| Page origin | BIP 17 guest cycles | BIP 18 guest cycles |
| --- | ---: | ---: |
| 0, 0 | 317,629 | 268,221 |
| 32, 0 | 317,835 | 268,427 |
| 32, 32 | 317,893 | 268,485 |
| −17, 31 | 278,267 | 234,248 |
| 57, −11 | 249,389 | 193,353 |
| 64, 64 | 219,661 | 138,957 |

All 24,576 output tile bytes match the exact BIP 17 source
(`2e5fd761e431b98cb188ab4cde4d685fb973e18b`). 102,400 phase
coordinate checks, 256 packed outside rows, exact existing host terrain
cache tests and full host suite passed. On the playable ROM, linked
weather tested 33 actual terrain changes and pilot-flood recovery; the
tall Map Maker preserved SRAM and its intentional edit; DUAL VIEW role
swap and exit and the official 1,408 OAM matrix checks passed. The older
extra Moat test's assumption that every sampled camera sees an actor or
scenery at all times failed in both the exact BIP 17 and BIP 18 ROMs;
the same trace still reports exact matrices when recording sprite counts.
Both mixed BIP 17/18 host directions passed Spiral and ANT.EYE with mGBA.

Reproduce guest timing with:
`python3 tools/test_eye_floor_recenter_cycles.py <bip17-source> . <mgba-link-core> <output>`.
These are operation timings, not a frame-rate or physical-device result.
