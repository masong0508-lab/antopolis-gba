# BIP 13: Blueprint crossings (GBA)

In Map Maker, START → WHOLE MAP, then hold SELECT and tap L.

- **Disconnected nests:** the cursor identifies a single tile that,
  once raised or lowered to the shown terrain, connects both nests.
  It chooses the fewest height steps, then the shortest repaired route.
- **Already connected:** the cursor jumps to the middle of the
  currently authored shortest route. SELECT+R still shows that route.
- **No one-cell solution:** the locator says so and leaves the cursor
  where it was. It does not pretend a wide river is a one-tile ford.

Tap A to place your editing cursor there. No terrain changes until
you use a real paint tool. In the editor, B picks the terrain under the
cursor, L/R select the adjacent paint tool, and A applies it. B/START
cancel out of the blueprint without moving. SELECT alone still goes to
the origin. The search uses the actual finished home/red distance fields,
and repeats reuse the answer until a real edit invalidates it. This
feature does not alter Classic behavior, SRAM format, or link protocol.

Minimap rendering now classifies each visible terrain cell once, reusing
packed 4bpp rows and colors wherever the projected pixels repeat. This
does not simplify terrain, change colors, alter GPS/cell coordinates,
or skip animation or simulation frames.

## Verification

- Native mGBA accepted the exact suggested ford painted manually, showed a
  midpoint 54 steps from home on the connected 108-step route, correctly
  refused a two-cell barrier, and found both raise and lower cliff ramps.
  Final authored SRAM was verified byte-for-byte against expected maps.
  BIP 12's path overlay, brush-switch/undo/redo, rectangular map edges,
  both BIP 12↔13 host permutations, linked Classic and DUAL VIEW passed.
- Host reference BFS tried each viable elevation on disconnected maps.
  BIP 13 agreed on 6,080 disconnected boards (5,464 valid repairs and
  616 with no one-cell fix); coverage includes every 3×3 configuration
  with the two fixed nests, plus generated larger boards.
- Host packed preview: all 746,496 pixels match old output across 81
  dimensions. At 32×32, terrain classifications fell from 9,216 to 1,024
  per preview; across the 81 tested dimensions, from 524,928 to 331,776.
- Native mGBA: all six 32×32 editor previews completed in 8 instead of
  14 video refreshes, measured from the same input until the full image
  stops changing. Paired map pixels matched after masking only the
  independently pulsing cursor rectangle. No hardware FPS claimed.
