# BIP 14 GBA: Preview the crossing before painting

In Map Maker, open **Whole Map** and hold **Select + L** on a map with
disconnected nests. Along with the precise BIP 13 elevation suggestion,
the map now traces both proposed approaches in lilac and marks the changed
tile in gold. **IF BUILT** is the projected shortest nest-to-nest walk length,
not a claim that there is a route now. Press Select + R to hide or show the
plan and A to move the editor cursor to the chosen tile without painting.
The authored route remains cyan, and a two-cell barrier does not get a fake
preview. All changes to terrain still require the normal editing tools.

Map markers now index precomputed pixel centers from the exact displayed
minimap spans, instead of dividing four times per marker. This preserves how
terrain, cursor and overlays line up, including narrow maps and borders.
The tables add 192 static bytes. This pass does not change ANT.EYE movement,
save format, shared simulation, or link protocol.

Verification:
- Full host suite passed; every 893,952 marker center matched the reference
  formula. For 6,080 disconnected test maps, including 5,464 qualifying
  repairs, the two legally connected downhill paths summed to the exact
  shortest distance of the independent brute-force repair BFS.
- mGBA showed the 108-step ford plan before paint. It toggled off and on
  exactly in the affected map pixels while the comparison screen stayed
  unchanged. The suggested cell stayed water until manually painted.
  Both higher and lower ramps, the linked route midpoint, a wider impossible
  river and exact SRAM bytes passed.
- Existing Blueprint route/edit-undo, Scout Map, linked Classic, both
  BIP13/BIP14 host permutations and DUAL VIEW passed in mGBA. Six 32×32
  minimap timings retained BIP 13's 8-refresh result (BIP 12: 14 each),
  with the same stable map pixels outside the cursor mask.
- No physical GBA, link cable, hardware FPS or frame-time claim.
