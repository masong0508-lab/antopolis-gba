# BIP 10: scout map (GBA only)

In Classic, press START and choose MAP. In Map Maker, press START and choose
WHOLE MAP. Both show the same unobstructed terrain picture and a solid cursor.
The information line shows the pointed-to cell's one-based grid position and
whether it is water, sand, grass, hill, a food patch, or a nest.

| Input | Result |
| --- | --- |
| D-pad | Inspect nearby cells; holding repeats |
| L / R | Inspect the home / red nest |
| SELECT | Return the map cursor to where you opened the map |
| A | Move the game/editor cursor to the inspected cell |
| B / START | Close the map without moving the game/editor cursor |

The map marker and status line repaint only when the inspected cell changes.
The same map-picture code in NEW GAME and the map inspector prepares two
96-entry projection axes once per draw; it removes repeated per-pixel
coordinate division without changing map scale, padding or tile colours. No
simulation, serial protocol, link build ID, or SRAM format was changed.

## Verification

- `make test`: all host regressions, including 1,769,472 exact coordinate
  comparisons against the old projection for every axis size from 1 to 96.
- Real mGBA splitscreen ROM route: Classic checks shortcuts, cursor
  commit/cancel and nest labels. Map Maker checks a 32×96 saved map, both
  landmark coordinates, one-based origin restoration, a food label and a
  byte-for-byte authored map save after inspection.
- BIP 9 and BIP 10 native solo browsing captures match byte-for-byte in the
  selected The Moat preview and the first live-game checkpoint.
- Native mGBA splitscreen lobby: BIP 10 paired with itself, plus BIP 9↔BIP 10
  with both host permutations. Shared 32×32 Spiral terrain, independent
  ANT.EYE, safe exit and return to the previous local lobby selections passed.
  The same-build ELF checks both native nest positions and no serial error on
  return to strategy.
- No physical cable/controller or hardware FPS measurement.
