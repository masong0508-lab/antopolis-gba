# Army Dispatch Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan task-by-task.

**Goal:** Restore accessible army commands and protect nest pathfinding while preserving the existing game.

**Architecture:** One nonrecursive panel state retains building and army controls. An existing scratch union supplies independent synchronous route workspace.

**Tech Stack:** Freestanding C, ARM7TDMI, native C regression harnesses, linked mGBA.

**Spec:** `docs/superpowers/specs/2026-11-29-army-dispatch-design.md`

## Global Constraints

- Work on latest main and publish only normal fast-forward updates; no new PR.
- Preserve game content, all 56 mission IDs, seven completion bytes and save layouts.
- No additional permanent EWRAM; reuse the existing 38,400-byte scratch union.
- Preserve RNG cadence, search traversal order and shared destination semantics.
- Shared behavior uses matching A7F cartridges after this pass.

## Review Focus

- Newly formed army and occupied barracks: both army and building actions remain reachable.
- Several co-located armies: every living friendly slot can be selected, with stable wrap and no hostile selection.
- Revalidate the selected slot before confirming a destination in Empire and City. A stale target leaves the route and orders intact. When a free slot is allocated, invalidate March references to its former occupant in both saved player cursors and the active cursor.
- Cancellation and the five-row barracks menu: inputs return correctly and text remains inside the screen.
- Orders between slices of either nest search: reference distances stay exact, including water/ridges/rectangles.
- Scratch use around battle and generation: route computation never changes the live nest queue or increases union storage.

### Task 1: Deliver verified army dispatch and independent route work

**Files:** Modify `src/main.c`, `src/empire.c`, `src/city.c`, `src/mp.c`, `Makefile`, `README.md`, `MULTIPLAYER_TESTING.md`, `.gitignore` and `.github/workflows/build.yml`. Add native production-function tests and run a cartridge dispatch regression in the existing link-smoke job.

**Interfaces:** Existing `panel_open(void)`, `new_army(...)`, `efield(u8 tx, u8 ty)`, `bfs_start(u8 t)`, `bfs_run(u16 budget)` and `bfs_tick(u16 budget)` retain their calling contracts. Add internal panel-selection helpers only where they remove repeated logic.

- [x] Add a real panel regression: form 20 warriors at (6,8), reopen the occupied nest, select ARMY ORDERS and March, assert `etgt`, selected slot, troop conservation and retained building controls; cover cancellation, multiple/dead/enemy slots and the unlocked barracks.
- [x] Add a production search regression comparing every valid field cell with an independent four-neighbor flood fill. Cover both interrupted teams, 32/64/96 and rectangular worlds, water/ridges, budgets 1/200/250/450 and repeated orders. Confirm baseline fails for the reported reasons.
- [x] Implement the nonrecursive occupied-tile panel, deterministic L/R army selection, and separate route queue in the existing union. Keep the union at 38,400 bytes. Set MP_BUILD to A7F and document player controls.
- [x] Run focused tests, `make test`, build the GBA ROM, and run a real-ROM form/select/march route with the linked emulator. Record exact commands/results and any baseline warnings.
- [x] Self-review and commit source/tests/docs on local main; root performs independent review, final CI and normal push.
