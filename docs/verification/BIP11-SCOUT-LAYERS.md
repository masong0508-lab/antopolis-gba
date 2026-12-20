# BIP 11: Scout layers and route inspection (GBA)

Open MAP in Classic pause or WHOLE MAP from Map Maker. The WALK line lists
immediate directions where a colony ant can step on dry terrain. A map edge,
water or a two-level cliff blocks that direction. The line shows local
steps, not a guarantee of a continuous route to a nest.

In Classic, hold SELECT and press R to hide ants and reveal the terrain,
nests and food they cover. Repeat to restore the ants. Release SELECT
without using the shortcut to return to the entry cursor. R alone still
jumps to the red nest. L, A and B/START retain their BIP 10 actions. Map
Maker stays on the terrain layer and labels it as such.

The layer shortcut redraws at most 48 marker pixels, restoring the exact
underlying terrain, food or nest tile colours even where ants overlap.
The minimap now displays the final fractional row or column that used
to disappear on some rectangles. Centering uses pixels that actually
belong to the inspected cell, rather than rounding into adjacent terrain.

## Verification

- Full host suite passed. Projection checks compare 1,769,472 pixel
  coordinates and recover 4,096 clipped final edge samples across
  1..96 dimensions; 893,952 marker center checks recover the original cell.
- Native mGBA game controls verified both tap-chord and held-SELECT layer
  toggles, the visible absence of moving dots, and byte-exact minimap pixels
  after restoring them. Classic and Map Maker preserve all BIP 10 shortcuts.
- Native Map Maker route tested 32×96 authored terrain including both directions
  of a steep cliff, a ramp, immovable water, the map edge and untouched save
  bytes. The final berries render on both 32×56 and 56×32 clipped-edge fixtures.
- Matched BIP 10 and BIP 11 New Game The Moat and first live scene screenshots
  are identical. Same-revision and both mixed BIP 10/BIP 11 host roles passed
  the shared Spiral, independent ANT.EYE, lobby restoration and safe link exit.
  Native Classic co-op and DUAL VIEW role swapping passed as well.
- No simulation, link build ID, protocol or SRAM format changed.
  Physical hardware/FPS and physical link cable timing remain untested.
