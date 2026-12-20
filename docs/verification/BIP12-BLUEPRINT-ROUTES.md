# BIP 12: Blueprint routes (GBA)

In Map Maker, press START and inspect the PATH line. A connected design
shows the shortest number of walking steps between nests; a disconnected
design still warns that play will cut a route. The editor does not repair
or modify the authored terrain.

Open WHOLE MAP in that menu. The top-right number shows the inspected
cell's shortest walking distance to the home nest, or NO ROUTE HOME.
Hold SELECT and tap R to draw or hide one shortest nest-to-nest path in
cyan. It follows the actual colony's water and slope rules. On a
disconnected design, the same action reports NO NEST ROUTE without drawing
a line. A commits a cursor jump, while B/START cancel and Select alone
returns to the opening cursor. The Classic scout controls are unchanged.

The preview reuses the editor's completed home distance map. It paints
and restores only path cells, adds no full-world storage, and cannot
change undo history, saves or linked behavior. Reopening the edit menu
while terrain and nests are unchanged uses the existing route and berry
summary. Actual paint, nest moves, new land, clear, resize, and undo/redo
invalidate that summary. The ordinary brush stroke mask still resets
at the start of every stroke, including tool switches mid-stroke.

## Verification

- Full host regressions: the exact route trace matched 63,886 traversed
  steps in 1,284 reachable cases and rejected 156 disconnected cases.
  A 4,654-step winding route and corrupt/truncated-field limits passed.
- Paired 32×96 native mGBA map editor: one bridge versus a disconnected
  colony, correct 108-step route, cyan overlay and exact pixel restoration,
  no route in the isolated half, one-cell bridge removal and undo/redo.
  Confirmed authored terrain remained byte-identical after undo, save
  and reopen. The held-A brush-change regression also passed.
- Eight paired 96×96 menu timing measurements: first opening took 14
  guest refreshes on both builds. The next seven took 14 each before
  and 5 each after. This measures pause-menu response on mGBA, not
  overall FPS or real hardware timing.
- Classic scout controls, rectangular edges, square/tall Map Maker saves,
  nest relocation on resize, same-revision Spiral and both BIP 11↔12 host
  combinations, linked Classic co-op and DUAL VIEW role swapping passed
  native emulator checks. No physical cable or machine tested.
