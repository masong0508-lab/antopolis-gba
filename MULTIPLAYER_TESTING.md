# Multiplayer validation: GBA

The normal artifact is **empire-ants.gba**, from GitHub Actions > Build ROM.
Use the **same current ROM bytes** on both connected GBA consoles or two
linked mGBA cores. This is local GBA link-cable multiplayer; not IP networking.

## Shared Empire army dispatch

Use matching A80 cartridges. In **CO-OP EMPIRE > LINK CABLE**, start a free-play
map with a rival. Move P1's cursor to the nest and choose **FORM AN ARMY**.
Reopen the nest and choose **ARMY ORDERS**. The build menu remains available.
On a tile with multiple friendly armies, use L/R in the orders panel to cycle
through them. Press B to return to the building or to close orders on open ground.

Choose **MARCH: PICK A PLACE**, move to water and press A. Both screens should
show **CHOOSE DRY GROUND** with the army still at the nest. Keep the selection
open, move to reachable land and press A.
Both consoles should show the same army leaving the nest. The automated
cartridge check uses P1's controls and checks the troop count, selected slot
and arrival on both consoles. It also compares the published route before and
after the rejected order and reads the denial text from both displays. Run it against the matching ROM and ELF:

```sh
python3 tools/test_army_dispatch_rom.py build/empire-ants.gba /path/to/linked-core.so --elf build/empire-ants.elf
```

## Smoke test A: existing shared world

1. Start both copies. Choose **2 PLAYERS > CO-OP CLASSIC > LINK CABLE**,
   and START on both consoles.
2. Confirm both participants reach the same map, with independent cursors,
   and that changing land, carrying food, and spawning ants is reflected
   in both games.
3. Play for several minutes. A LINK LOST or OUT OF SYNC screen is a failure
   unless the cable was deliberately disconnected.

## Smoke test B: simultaneous 3D co-op (new)

1. While the linked Classic co-op map is running, press **SELECT+START**
   on either controller. Both screens must enter ANT EYE without requiring
   the other player to press a button.
2. P1 and P2 should receive **different living black workers**, and each
   GBA should show its own camera, not mirror the other player's view.
3. Hold UP on P1 while P2 stays idle. Only P1's worker should travel.
   Now walk and turn with P2; each worker must stay visible to the other
   and neither may pass through impassable water or cliffs.
4. Collect food with either worker and return to the black nest. The food
   tile disappears in both maps, stock/AP increases in the shared game,
   and the carrying indicator clears.
5. Hold B to lay a scent trail and check later that ordinary workers use it.
   Press A next to a red ant or enemy queen; the opponent's health or living
   ant count must reflect the hit on both consoles.
6. Press SELECT to swap workers. Neither player may take control of the
   worker the other is already piloting.
7. Press START on **either** GBA. Both should leave first-person view and
   return to the same cooperative strategy game, with the pilots' final
   positions visible on the map.

## Shared Ready screen regression (all DUAL VIEW transitions)

The rules, each result screen and the final score now require independent
confirmation from both linked consoles. To reproduce the old one-sided
advance bug, press **A on P1 only**, then keep P2 untouched. Both devices
must remain on the same card, with P1 READY and P2 WAIT. Press **A on
P2**, but hold P2's button while P1 releases: neither may enter the next
world until **both** have released A/START. Repeat after the first 90-second
run and at the final score. A button held over from a previous menu must
not count as a fresh confirmation.

The automated `--scenario chase` exercise deliberately confirms P1 and P2
at different times on the briefing, score and swapped-role briefing. It
also checks that a scout cannot enter 3D after only the guide is ready.
These emulator results do **not** certify physical link-cable timing.

## Smoke test C: DUAL VIEW, cooperative 2D / 3D expedition

1. Both ROMs choose **2 PLAYERS > DUAL VIEW > LINK CABLE**. SAME GBA
   remains unavailable for simultaneous independent camera views.
2. Both players press A/START on the shared briefing. Run one puts P1 on
   the overhead GUIDE map and P2 in the first-person SCOUT ant view.
3. Guide: navigate the map with D-pad. Press A on passable reachable
   ground at least 3 tiles from the scout to place a marker. The marker
   must appear on the overhead map and as a **? bearing** on the 3D compass.
   A on water, unreachable ground, or the scout's current tile must fail.
   B must move the guide cursor to the scout's real position.
4. Scout: find **% food** on the compass, collect it by walking and deliver
   to the **$ home nest**. A runs using limited sprint energy, B lays scent,
   L/R strafes. Walking to the guide marker consumes it and adds up to
   20 sprint-energy points. Both clients must agree on that event.
5. Both players must see the same colony, food, queen state and delivered
   food count. A periodic refill must keep nearby food obtainable.
6. After three deliveries, the shared expedition succeeds. If time runs
   out or the scout dies first, it ends without the +3 completion bonus.
   Neither case should produce a competitive hunt result or individual winner.
7. Start the second run and confirm **P2 becomes GUIDE** on the map and
   **P1 becomes SCOUT** in ANT EYE. The new world is generated fairly.
8. After the two runs, show **one team score**: +1 per delivery, +3 per
   completed run. Pressing START during a run quits both safely.
9. Verify the real GBA cable, sound, packet synchronization, cursor-to-scout
   teleport, waypoint feedback, marker validation, stamina, berry delivery,
   and real-world frame rate manually; the existing linked emulator smoke
   covers setup, both camera roles and return rather than every objective.

**Automated evidence:** the new `tools/linked_smoke.py --scenario chase`
is exercised by CI alongside `--scenario co-op`. A two-core mGBA run
successfully tested the asymmetric views, independent input, the complete
first round, result card, second arena, P1/P2 viewpoint swap and a safe
exit, with 12 real paired screenshots; see
https://github.com/masong0508-lab/antopolis-gba/actions/runs/44861116040.
This is emulator evidence, **not** a claim of real-hardware FPS or
complete mechanics/long-session verification.

## Recovery and regression

- Unplug the cable during a 3D session. Both devices should eventually
  abort to LINK LOST; rejoin with a **fresh match** (there is no live resync).
- Test VERSUS and the older EMPIRE/CITY/ANTVERSE linked strategy modes
  separately; 3D co-op is currently Classic-only.
- Test SAME GBA alternating turns, including entering/exiting the ordinary
  ANT EYE view from the pause menu.
- Observe slowdown, audio skipping, 3D legibility and peak memory on the
  real target hardware; passing the GitHub compiler workflow alone does
  not verify these conditions.

## Technical invariants

- Link payload: 10 key bits, two rolling checksum bits, four sequence bits.
- Build/protocol token: `0xA76`; both cartridges must match.
- Guide waypoint legality, shared scoring, fractional map positions and
  deterministic berry buckets use pure host-tested helpers. Run `make test`
  before building the ROM.
- A seeded 8-phase pass restores up to eight reachable berries, about every
  128 linked frames. It never reads local camera state to choose tiles and
  writes BG map tiles only on the map-rendering console. The host test checks
  every hash bucket without needing an ARM toolchain.
- SIOMLT_SEND is populated **before** starting each master-clocked transfer. A received packet is rejected if its sequence number, local echo, hardware player ID, or SIO error bit is invalid.
- Only the presentation camera is local; input and world mutations are
  processed in stable **P1 then P2** order on both devices.
- Each player owns a different worker; AI must not move a human-owned worker.
- No dynamic memory allocation or additional framebuffers in the mode.

**Current validation:** automated two-instance mGBA integration **PASSED**
(2,845 emulated frames in workflow run
https://github.com/masong0508-lab/antopolis-gba/actions/runs/44859788127).
Both ROMs entered a connected CO-OP CLASSIC match (confirmed by saved
link-achievement flag 48); both subsequently entered live 3D ANT EYE
(confirmed by saved achievement 7), accepted separate P1/P2 controller
inputs, and returned to their map views. Eight genuine dual-emulator
screenshots and the assertion report are preserved as an Actions artifact.
The subsequent run also passed and contains the matching native emulator
core and ROM for repeatable replay:
https://github.com/masong0508-lab/antopolis-gba/actions/runs/44859806374.

**Not yet validated:** physical cable hardware, actual GBA FPS and sound
quality, long-session desync, unplug/replug recovery, and every alternate
GBA multiplayer game mode. The automated first-person test exercises the
entry, input and exit path, not every co-op mechanic or win condition.

## BIP9: 2 Players map browser

From the title choose **2 Players**, highlight **MAP**, and tap Left/Right
for one map or hold either button to scroll. The map browser shows the
position out of 11, map name, and a short terrain hint. It skips MY MAP
(which is still in single-player), and hand-made maps show their fixed
dimensions in place of an ineffective size choice. Holding Left/Right
does not cycle different games, scenarios, or generated-world sizes.

In **CO-OP EMPIRE** and **CO-OP CITY**, Left/Right on the free map row
actually picks a map. Press **A** on that row to browse chapters or
scenarios instead; press **A** again to return to your previously
selected free map. The chapter/scenario still picks its assigned map.

With **LINK CABLE** selected, both players press **START**. The cable
host's (P1) map and settings apply to both systems for that match; returning
to the lobby restores each player's own choices. The link packet layout,
protocol revision and battery-save format are unchanged.

Native test (run after building with the ARM GBA toolchain):
```sh
python3 tools/test_mp_map_lobby_rom.py build/empire-ants.gba \
  /path/to/mgba-splitscreen-libretro.so build/lobby-proof \
  --elf build/empire-ants.elf
```
The test reads real emulator pixels and, with the matching ELF, reads the
authored map ID and nest positions from live emulator state. It drives both
GBAs from the main title, checks different selections before connection,
confirms both entire 32×32 Spiral terrain grids after joining, and pilots and
leaves the linked ANT EYE before quitting back to the two local selections.
This is emulator evidence, not physical link-cable or timing verification.

While browsing multiplayer, the selected map is also remembered separately
from the NEW GAME catalog until the GBA is reset.
