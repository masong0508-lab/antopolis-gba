# Army Route Reliability Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Truthful, terrain-aware army orders with less redundant route and defense work.

**Architecture:** A candidate BFS uses the existing generator/battle union; only
accepted routes replace the shared u16 field. A small transient target cache is
invalidated by terrain mutation and reused by repeated orders. Peaceful ticks
skip the defense-building scan after all army effects finish.

**Tech Stack:** Freestanding C, ARM7TDMI, native C/Python regressions and linked mGBA.

**Spec:** `docs/superpowers/specs/2026-11-29-army-route-reliability-design.md`

## Global Constraints

- Preserve 56 missions, existing modes/assets/controls, saves, RNG calls and packet layout.
- Keep the shared March/Attack destination contract and deterministic E/W/S/N traversal.
- Keep 128x96 capacity, 128-column stride, full u16 distances and independent nest queue.
- `gen_scratch` remains 38,400 bytes; EWRAM remains 250,432 bytes. At most four transient cache bytes may be added to ordinary RAM; no new save fields.
- Advance GBA matching-ROM revision A7F to A80. Work on main; parent owns publication and package.

## Review Focus

- Water-origin recovery and distance values beyond 255 must survive candidate search/publication.
- A failed command from either co-op player must leave the other player's route/orders intact.
- Terrain changes after earlier armies moved in a tick must affect later followers safely.
- Pending home BFS is not authoritative evidence of disconnection.
- Setup/load and unchanged-target caches must not reuse another world's route.

### Task 1: Deliver transactional orders, route refresh and peaceful-tick savings

**Files:** Modify `src/main.c`, `src/empire.c`, `src/city.c`, `src/mp.c`, `Makefile`,
`README.md`, `MULTIPLAYER_TESTING.md`, and affected native/ROM tests. A small
`src/army_route.h` may contain the pure candidate-search helpers if it improves
host testing; wire it into build dependencies. Add `tools/test_army_routes.py`
and a focused C fixture as needed. Keep existing regression coverage intact.

**Interfaces:** Keep `march_to_cursor()` shared by Empire and City. Keep or
adapt internal `efield(u8 tx,u8 ty)` setup callers consistently. Add an isolated
`army_route_changed()` hook to common `draw_around` while `emode` is active and
the direct City flood mutation. The hook marks freshness only. The actual
search owns scratch synchronously and never changes `bq` or active nest jobs.

- [x] Write failing production tests for water March, disconnected March while
  another army is marching, nearest unreachable rival with a reachable alternate,
  the wall at x=4 with openings y=1/y=3 and dig at (4,3), and unavailable Home.
  Assert each specific outcome, preserved field/order bytes on denial, sounds and
  usable retry. Use the pinned audit at `../gba-continuation-probe.py` as evidence.
- [x] Add candidate/publication cases for both interrupted nest searches, maximal
  rectangles, winding distances over 255, cliffs, all four flooded-origin exits,
  source equal to target, nearest-rival ties, all-rivals-unreachable, and both
  player's saved cursors through each map handler. Verify baseline failures.
  Include a wet source with rival nests in two separate adjacent shore
  components, and home-field failure while team one is running versus a fresh
  edit during that team-one search.
- [x] Implement candidate BFS using queue plus visited bytes within existing
  scratch and layer markers to replay exact distances; preserve published field
  until validation succeeds. Use complete target-rooted search for accepted
  orders, with a finite legal neighboring route for a water origin. Attack may
  perform one source connectivity scan to filter rival candidates before its
  final target search. Do not let scratch contents masquerade as cached state.
- [x] Integrate denials and valid command behavior exactly as specified. Implement
  transient target/freshness initialization and invalidation. At movement time,
  refresh dirty active routes before use; cancel only affected disconnected
  March/Attack orders. Home failure is conclusive only when no home-route refresh
  is pending. Preserve the current route even when all alternative attacks fail.
- [x] Add the post-movement live-hostile gate before defense-building scanning.
  Compare original and amended health, target selection, effects and RNG on
  peaceful, one-hostile, multiple-hostile, and live-zero-strength cases.
- [x] Measure queue work for repeated unchanged 96x96 goals, invalid water,
  same-goal after edit, and multiple edits before next movement. Assert zero
  candidate expansions for the unchanged repeated goal and immediate water
  rejection, a refreshed detour after excavation, and reduced peaceful scans.
- [x] Extend `tools/test_army_dispatch_rom.py` or a focused companion with real
  linked A80 rejection/retry, readable feedback and intact peer troop state.
  Run the pre-change cartridge to show the new scenario fails for the intended
  reason. Existing ordinary dispatch must remain covered.
- [x] Run `make test`; build with
  `PATH=../toolchains/bin:$PATH make PREFIX=../toolchains/arm/usr/bin/arm-none-eabi-`;
  run affected actual-ROM tests with `../baseline/gba/linked-core.so`; compare
  memory and warning messages with `../continuation-baseline/gba`. Record exact
  commands/output, operation counts and ROM/ELF hashes in the task report and
  `docs/verification/2026-11-29-army-route-reliability.md`.
- [x] Self-review, check the plan items actually completed, and commit source,
  tests and docs on local main. Parent handles independent review, publishing
  through the connected GitHub app, exact remote CI and new ROM delivery.
