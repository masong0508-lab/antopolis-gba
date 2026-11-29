# GBA army dispatch implementation and verification

Local main commit `686a06fa33f84b8ddda33cddd0dd62a03bf271a7` descends from `9aaae6282cd6365ae57c781efc921a84e0934e6d`. The commit includes the owner’s AGENTS.md, design, plan, gameplay changes, tests, workflow and controls documentation. The implementation agent left publishing and hosted CI verification with the parent. Local main was clean and one commit ahead of origin/main after committing.

## Gameplay changes

The shared Empire/City panel adds ARMY ORDERS after the existing building actions. The unlocked barracks displays five actions on rows 9, 11, 13, 15 and 17. Costs and button hints use rows 18 and 19. Opening the orders panel on a building keeps the selected building row for B. On open ground, B closes orders, and START closes either view. The panel pauses simulation, snapshots living friendly slots in increasing order and wraps both ways with L/R. The screen displays the selected ordinal and count for stacked armies. Empire and City HUDs show the army action on occupied buildings.

The synchronous destination search uses a union member within existing generator/battle scratch. Generation completes before the initial destination search. Modal battle drawing finishes before map/order input resumes. The nest jobs still use their dedicated queue, original traversal order, budgets and publication logic. Formation, troop accounting, four order choices, RNG and valid shared destination behavior retain their existing contracts.

Review also found that destination confirmation previously changed the route after a selected army died, and could issue a movement order to a rival that reused the slot. The revised Empire and City input handling rechecks range, life and allegiance before changing any orders or the field. A rejected order clears destination mode, reports ARMY NO LONGER AVAILABLE and plays the denial sound. The design and plan document this extension. The final allocator correction below also protects against another friendly army taking a pending selection’s slot.

## Red evidence

Commands below ran from <workspace>/antopolis-gba.

- `python3 ../gba-audit-repro.py` replayed the pinned original functions. It formed 20 warriors at (6,8), reopened the nest, displayed only formation and building actions, then returned NO GUARDS TO SEND. With a 450-cell slice on uniform maps, the numbers of incorrect cells on interrupted teams 0/1 were 537/543 on 32×32, 3,615/3,604 on 64×64 and 8,735/8,712 on 96×96. The other team was exact in each case.
- Before production edits, `python3 tools/test_army_dispatch.py panel` and `python3 tools/test_army_dispatch.py paths` failed. A later replay of the final committed test harness against the three sources extracted with `git show 9aaae62:src/{main,empire,city}.c` reproduced the same failures. The expected ARMY ORDERS row at y=13 was blank. The 32×32 reference at (0,0) from (1,1) was 2 while the game reported 65535.
- Before the stale-confirmation fix, the panel harness drove both production map input branches. A confirmed dead slot overwrote destination (18,20). The assertion checking cleared targeting and preserved route failed. The final fixture checks dead, reused rival and out-of-range slots, ordinary cancellation, and conversion of attacking allies to marching on a valid order in both modes.
- `python3 tools/test_army_dispatch_rom.py ../baseline/gba-local/empire-ants.gba ../baseline/gba/linked-core.so --elf ../baseline/gba-local/empire-ants.elf --out build/army-dispatch-baseline` failed on the baseline cartridge after 2,872 frames. Formation and ordinary build access passed, but the linked nest panel had no ARMY ORDERS row (493 glyph pixels differed on P1). See build/army-dispatch-baseline/report.json and failure.png.

## Green evidence

| Command | Result |
| --- | --- |
| `python3 tools/test_army_dispatch.py` | Both production function suites passed with C99, pedantic warnings as errors and optimization. |
| `make test > ../gba-dispatch-native.log 2>&1` | Entire native suite passed, including campaign, mission, City, battle, multiplayer and rendering regressions. |
| `PATH=../toolchains/bin:$PATH make PREFIX=../toolchains/arm/usr/bin/arm-none-eabi- > ../gba-dispatch-build.log 2>&1` | ARM7TDMI build, objcopy and gbafix succeeded. The 61 compiler/assembler warnings matched the baseline after removing location prefixes, including the pre-existing .data.iwram section attribute diagnostic. |
| `python3 tools/test_army_dispatch_rom.py build/empire-ants.gba ../baseline/gba/linked-core.so --elf build/empire-ants.elf --out build/link-smoke/army-dispatch > ../gba-dispatch-rom.log 2>&1` | After 3,214 frames both A7F clients held (5,43) with all 20 warriors, having formed at (4,43). Replayed the release ROM and verified matching ELF load bytes. |
| `../toolchains/arm/usr/bin/arm-none-eabi-size -A ../baseline/gba-local/empire-ants.elf build/empire-ants.elf` | Both ELFs allocated 250,432 bytes EWRAM, 3,648 bytes .data and 20,504 bytes .bss. The corrected .text section grew by 800 bytes, from 437,880 to 438,680. |
| `../toolchains/arm/usr/bin/arm-none-eabi-nm -S build/empire-ants.elf` | gen_scratch at 0x02010840 remains 0x9600 (38,400) bytes. The independent nest queue bq at 0x02019e40 is 0x6000 (24,576) bytes. |
| `git diff --cached --check` | Passed before commit. |

Native path checks cover 120 scenarios with uniform and obstructed terrain, water gates, ridges, an isolated tile and rectangular maps, including maximum 128×96. Budgets are 1, 200, 250 and 450. Each interrupted team receives two independent route requests while active. Every occupied portion of its live queue is checked across each order, every valid tile in each route and both published nest fields is compared to the independent coordinate-based reference, and uninterrupted controls exercise each fixture. Native panel checks cover both build menus, training costs, demolition, stack wrap in both directions, displayed index, cancellation and troop conservation.

The cartridge test unlocked Empire with normal inputs and selected CO-OP EMPIRE over LINK CABLE. P1 alone moved to the nest, formed, reopened the occupied building, chose Army Orders and March, then confirmed a reachable tile. The test read both peers’ state and matched actual rendered menu text. Results and screenshots are in build/link-smoke/army-dispatch/. CI now runs this scenario against its compiled GBA/ELF pair and retains the report, pictures and serial log.

Final local ROM size is 442,328 bytes and SHA-256 is `21a89b382b1f745d5e2c67c5ef2b11c32f107e741d83756decb8be876b97cd7b`. The ELF SHA-256 is `3f59933e52a3c120b4ada9de3a2202e993f8fea0aa42ed8f6c8a441662e7b91b`. The linked core SHA-256 is `5e609921f214808ce308d5a0f8008f0d94d0817cff1be9d02fd6f1b8bd310abd`.

Shared gameplay now expects matching A7F ROMs. No mission, completion-byte or save layout changed. Physical hardware timing and frame rate were not measured.

## Review follow-up

Test-only commit `156c3260b7351d352dd2857ef85b5f88ea658346` follows documentation commit `0996212`. For each dead, hostile-reused and out-of-range slot in both map loops, the native panel fixture now requires the exact ARMY NO LONGER AVAILABLE message and one denial sound. Target cancellation, route preservation and unchanged orders are still asserted. `python3 tools/test_army_dispatch.py` passed both the panel and 120 map scenarios. Two independent temporary source mutations verified sensitivity: an empty message failed the exact-text assertion and removal of the denial sound failed the single-call assertion. That commit changed only the native fixture.

## Friendly army slot reuse in co-op

The review reproducer at base `3a89006ee2756038426879c694210eccfb8a221f` selected a 20-warrior army, freed its slot and formed a new 10-warrior army with the other player. Confirming the old order moved the replacement toward (18,20) and reported MARCHING!. The new regression first failed the assertion for the original route (1,2), the replacement’s Hold order and the other ally’s Attack order.

On successful allocation, `new_army` gives each pending reference to the reused slot the existing invalid index EAN. Both saved player cursors and the loaded cursor are checked, so a later cursor save cannot restore a stale reference. The destination mode stays open. Pressing A reports ARMY NO LONGER AVAILABLE and plays one denial sound. A fresh selection of the replacement proceeds normally. The allocator leaves other selections alone and changes no selection when all slots are occupied. The production file blob is `5e64fbd4573f4b79f0ffb2cfc99682e9a64a80d1` (`git hash-object src/empire.c`).

The native regression compiled production formation, panel, cursor load/save and map confirmation code. It exercised both player directions in Empire and City, two simultaneous pending references, a saved reference differing from the loaded cursor, full capacity and a fresh order for the replacement. These stale-slot cases ran natively. The linked cartridge regression exercised ordinary dispatch on the corrected ROM.

| Command on corrected source | Observed outcome |
| --- | --- |
| `python3 tools/test_army_dispatch.py` | All four player/map combinations, allocation controls, existing panel checks and 120 path scenarios passed. |
| `make test` | Entire native suite exited zero. |
| `PATH=../toolchains/bin:$PATH make PREFIX=../toolchains/arm/usr/bin/arm-none-eabi-` | ROM and ELF built. The 61 warning messages matched the baseline after removal of source locations. |
| `python3 tools/test_army_dispatch_rom.py build/empire-ants.gba ../baseline/gba/linked-core.so --elf build/empire-ants.elf --out build/link-smoke/army-dispatch` | Both linked A7F clients moved 20 warriors from (4,43) to (5,43). The report recorded success after 3,214 frames. |
| `../toolchains/arm/usr/bin/arm-none-eabi-size -A ../baseline/gba-local/empire-ants.elf build/empire-ants.elf` | EWRAM stayed at 250,432 bytes, .data at 3,648 and .bss at 20,504. |
| `../toolchains/arm/usr/bin/arm-none-eabi-nm -S build/empire-ants.elf` | The 38,400-byte scratch union and separate 24,576-byte nest queue retain their original addresses. |
