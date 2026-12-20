# BIP 16: ANT.EYE frame budget

- Compass markers and the scripted pilot use the same heading as before, but
  the 64-direction dot-product scan is now a quadrant rotation and at most
  five exact adjacent-score comparisons. The boundaries are derived from the
  rounded shipping sine table, not approximate angles. The lowest original
  heading still wins ties, including the last boundary through zero.
- ANT.EYE's 32 shared affine sprite matrices are invariant. Initializing the
  shadow slots once at startup moves 128 repeated halfword writes out of every
  3D frame. Sprite position, tile, flip and palette writes still work normally;
  map, chase and first-person use the existing DMA path.

Validated on the real GBA ROM in two mGBA systems: three entries/exits in both
camera styles, turns in each, and native DUAL VIEW role exchange and exit.
Host checks include 468,265 compass results (axes, exact crossover ties, full
small-coordinate grid and signed range probes), 16,384 affine projection tables,
and guards against other screens overwriting the matrix slots. Native Map
Maker retains both exact saved grids and read-only crossing previews. No map,
save, RNG algorithm, content or protocol format change. Counts above describe
less work, not a measured physical-device FPS increase.
