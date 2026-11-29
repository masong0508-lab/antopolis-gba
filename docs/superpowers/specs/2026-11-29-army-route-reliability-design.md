# Army route reliability and workload

The owner requested continued Ant improvements, optimization and expansion on
`main`, with preserved content and verified ROM delivery. This pass follows
`4997b2421431b6c85789ee19f48485ba8453f18e`. The delegated choices below are the
builder's decisions, not new requirements attributed to the owner.

## Evidence and intent

The production audit reproduced water and disconnected March commands replacing
the shared route, Attack nearest choosing an inaccessible rival, an excavation
discarding a march despite a seven-step detour, and a disconnected Go Home
waiting without feedback. Repeating a valid target on a 96-square map repeated
9,215 queue expansions. Forty staffed towers in a peaceful 160-building world
made 1,120 fruitless enemy-slot visits over four ticks.

Make orders truthful, keep moving armies responsive to terrain changes, and
avoid redundant route and defense work. Preserve the existing shared destination
for friendly March/Attack orders; independent per-army routes are a separate
feature and are not part of this pass.

## Approaches

Selected: build a complete candidate BFS in existing scratch, validate the
request, then publish its distances transactionally. A queue and byte visited
array fit in the existing 38,400-byte union. Packed tile IDs need only 14 bits;
bit 15 can mark each breadth-first layer, allowing exact u16 distances to be
reconstructed on publication without another distance map or search.

A separate reachability search followed by the old BFS is simpler but doubles
valid-command traversal. Per-army distance maps require much more RAM and change
the established order contract. Neither is selected.

## Required behavior

- March rejects water with `CHOOSE DRY GROUND` and disconnected dry land with
  `NO ROUTE TO THAT TILE`, one denial sound and no route/order mutation. Keep
  destination selection open for a retry. Stale army identity retains the
  previous cancellation behavior and `ARMY NO LONGER AVAILABLE` feedback.
- A valid destination, including the selected army's current dry tile, retains
  existing shared-route and allied order-conversion behavior. A route valid for
  the selected army need not connect every other army on a separate island.
- Attack nearest picks the nearest reachable living rival by existing Manhattan
  distance and original slot order on ties. No living rivals says `NO RIVALS
  LEFT`; living but unreachable rivals say `NO REACHABLE RIVAL`, with no shared
  route or orders changed. Existing adjacent siege behavior is preserved.
  A flooded source may exit into any legal height-one neighboring component;
  source connectivity must consider all such shores before ranking rivals.
- Terrain changes invalidate a transient cache of the shared target. Cover
  ordinary edits, bridge creation/deletion and direct City flood changes. Before
  a following army uses stale distances, rebuild once for that batch of edits.
  A later bridge destruction in the same tick must also be respected. Reuse the
  field for identical targets while terrain is unchanged.
- A dry target that becomes water or an army whose component is cut off stops
  that affected March/Attack with `ARMY ROUTE BLOCKED` feedback. Other armies
  that still have a legal route keep it. Permit the existing escape from a
  flooded current tile to height-one ground.
- Go Home keeps ordinary adjacent absorption and exact troop accounting. Reject
  an unavailable home route when the home field is current, and stop a returning
  army once with `HOME ROUTE BLOCKED` if it later becomes stranded. Do not infer
  failure from a home field while terrain search is pending; allow it to finish.
  With the current scheduler, `pdirty || bj_t == 0` makes a blocked home field
  inconclusive. Team one's search alone does not stale the newly published
  team-zero field; a fresh edit during it does.
- After army movement/combat, skip the defense-building scan when there is no
  live hostile slot. The gate is `alive && team`, including an alive zero-strength
  slot. With hostiles, preserve original building phase, first target and effects.

## Constraints and verification

Keep all 56 missions, modes, assets, controls, save offsets/bytes, RNG calls and
link packet layout. Advance matching-ROM revision A7F to A80 for changed shared
simulation. Preserve E/W/S/N BFS ordering, 128-column stride, 128x96 capacity,
full u16 distances and existing nest search queue isolation. Keep `gen_scratch`
at 38,400 bytes and EWRAM at 250,432 bytes. Up to four transient cache bytes in
ordinary RAM are acceptable; measure and report the actual change.

Use production-native regressions with independent BFS expectations, including
paths over 255 cells, both co-op players and map modes, terrain edits and cache
counts. Verify peaceful defense equivalence. Extend actual linked-ROM dispatch
coverage with a rejected destination and a successful retry, preserving both
peers' armies. Run all native tests, build, inspect memory, review, publish
normally to main and check exact-commit CI. Claim operation reductions only from
measurements; physical-console FPS remains unmeasured.
