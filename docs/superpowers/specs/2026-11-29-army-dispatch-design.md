# Army dispatch and route integrity

## Intent and authorization

Continue the owner's requested improvements directly on main. The latest GBA
baseline is `9aaae6282cd6365ae57c781efc921a84e0934e6d`. The history audit found all
43 retained development branches represented on main, including 21 complete-tree
matches for squash-integrated branch tips. No old branch needs remerging.

## Observed problems

Forming an army puts it on the home nest in HOLD mode, but that occupied tile
only exposes building actions. Its advertised order menu is inaccessible. A
second defect lets the synchronous army route search overwrite the queue of a
partly completed nest search; a 96x96 reproduction corrupted 8,735 home distances.

## Approach

Keep building controls and add an ARMY ORDERS entry when a living friendly army
shares the tile. Show the existing March, Attack nearest rival, Go home and Hold
actions in a nonrecursive panel state. Allow L/R to cycle living friendly armies
on that tile deterministically, with a visible selection indicator. B returns
to the building panel when opened from it; on open ground B returns to the map.
Enemy/dead armies never enter the selector. Recheck the selected slot on March
confirmation, since simulation continues while the destination cursor is open.
Allocating a free army slot invalidates pending references to its former occupant
in both players’ saved cursors and the currently loaded cursor. Keep destination
mode open so A explains the cancellation and B can still dismiss it. This also
covers a different friendly army taking the slot. For a dead, hostile or invalid
slot, cancel targeting and show feedback before altering the shared route or any
orders. All action rows fit above the footer.

Use a separate `u16 route_queue[MAXW * MAXH]` member in `gen_scratch` for the
synchronous route search. The union already occupies 38,400 bytes; the 24,576-byte
queue adds no EWRAM. Map generation and battle painting do not overlap interactive
route calculation. Preserve BFS traversal order and don't restart the nest job.

Alternatives considered: preferring armies over buildings hides construction and
training; restarting nest searches on each order risks starvation; allocating a
second permanent queue wastes RAM. The chosen approach restores both control
sets and protects concurrent search state without growing world storage.

## Constraints and verification

Preserve all 56 mission IDs and their seven completion bytes, existing game
modes, graphics, saves and army destination-sharing semantics. Advance MP_BUILD
from A7E to A7F because synchronized menu and route behavior change. Add native
tests compiling production panel/search code, prove their failures on baseline,
then run the full native suite, GBA build, and actual ROM order/linked regressions.
Verify union/link-map size and make no unmeasured hardware-FPS claim.
