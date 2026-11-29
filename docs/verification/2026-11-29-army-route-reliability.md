# GBA army route reliability verification

Gameplay and regression source commit `25eb4d8ee142a0b08bc63dcbf3780de9344c6f46` follows `4997b2421431b6c85789ee19f48485ba8453f18e`. The new matching-ROM revision is A80. On two linked instances, a rejected March preserved both copies of the friendly army and the published route. The host then chose reachable land and both instances delivered all 20 warriors.

## Player-visible changes

Both Empire and City keep the destination cursor open on water or disconnected land. An unavailable selected army still cancels the cursor. Accepted March and Attack commands retain the existing shared destination and friendly order conversions. Attack ranks reachable living rivals by Manhattan distance and original slot order. A flooded army may leave by any legal height-one bank. Existing adjacent siege resolution still runs.

A terrain edit marks the shared target dirty. The next eligible follower refreshes before stepping, including when an earlier hostile destroys a bridge in that same tick. An army that loses its route holds with feedback. A reachable army continues. Go Home checks the independent home field, deferring a conclusive failure during a pending edit or the team-zero search. A current home field remains usable while team one searches. During refresh, an adjacent army can still deliver through a legal edge. A new cliff prevents premature delivery.

## Reproductions and tests

Commands ran from the GBA repository. `build/routes-check/` holds the local logs, JSON reports and emulator images.

| Command | Recorded result |
| --- | --- |
| `python3 ../gba-continuation-probe.py` | The pinned A7F code accepted water and disconnected March orders, discarded a peer's valid route, chose the inaccessible rival, halted after the dig despite a seven-step detour, and left the stranded Home order active after 20 ticks. |
| `python3 tools/test_army_routes.py` before edits | Nine original behavioral/workload checks failed. Flooded-origin, long-distance and hostile-defense characterization checks passed. See `native-red.log`. |
| `python3 tools/test_army_routes.py interrupted reset defense empty-flood` and `python3 tools/test_army_routes.py adjacent-home` during implementation | Exposed an unnecessary search after a flood over existing water and delayed absorption after a distant edit. Both regressions passed after checking whether flood changed a height and whether the final home edge remained legal. |
| `python3 build/routes-check/baseline-src/tools/test_army_routes.py` | Final fixture replay against archived `4997b24:src` failed 13 named cases. The one-hostile, multiple-hostile and live-zero defense outcomes matched the amended simulation. |
| `python3 tools/test_army_dispatch.py` | Occupied-building orders, stack selection, replacement-slot guards, both saved cursors and both input modes passed. Both nest teams and the army field matched the independent coordinate-based reference in 120 scenarios. |
| `make test >build/routes-check/full-native.log 2>&1` | Full native suite passed, including all 16 named route scenarios, 56-mission catalog and progress checks, City simulation, battle, link logic, Classic and ANT EYE checks. |
| `PATH=../toolchains/bin:$PATH make PREFIX=../toolchains/arm/usr/bin/arm-none-eabi- >build/routes-check/final-build.log 2>&1` | ARM compile, link, objcopy and gbafix completed. The multiset of all 61 warning texts matched `../gba-dispatch-build.log` with only source locations removed. |
| `python3 tools/test_army_dispatch_rom.py ../continuation-baseline/gba/empire-ants.gba ../baseline/gba/linked-core.so --elf ../continuation-baseline/gba/empire-ants.elf --out build/routes-check/rom-red` | At frame 3,128, the host had selected water via controller input. The expected CHOOSE DRY GROUND text differed in 866 glyph pixels on P1. |
| `python3 tools/test_army_dispatch_rom.py build/empire-ants.gba ../baseline/gba/linked-core.so --elf build/empire-ants.elf --out build/routes-check/rom-final` | Both A80 instances rendered CHOOSE DRY GROUND with zero mismatched pixels. At (4,46) each still had its cursor pending, the original field, an empty home garrison and 20 warriors at (4,43). After retry both reached (5,43) and held. Total 3,438 frames. The test verifies the ELF load bytes against the tested ROM. |
| `python3 -u tools/linked_smoke.py build/empire-ants.gba ../baseline/gba/linked-core.so --out build/routes-check/classic --scenario co-op` | Both instances completed the cable lobby and synchronized ANT EYE entry. Both earned link and eye achievements over 2,845 frames. |
| `git diff --cached --check` | Passed before the implementation commit. |

The additional native fixture calls the complete production map handlers, order panel, dig, flood, building creation/removal, nest scheduler and army tick. It redirects the hardware keypad, clock, palette, object and tile registers for the host runs. Each player in each map mode attempts a denial while another army has a live march. It compares every army byte and the whole destination field, checks sounds and text, saves and reloads the cursors, and successfully retries.

The 128×96 winding route measures 6,190 steps. The independent reference suite also checks ramps, water, cliffs, rectangles and both interrupted nest searches at budgets of 1, 200, 250 and 450. An additional maximum-map fixture interrupts each nest team with one denied and one accepted command and checks the entire queue, work buffer, indices and active pointer. Other cases cover a two-shore flooded Attack, four flooded-origin exits, tie order, exhausted rivals, source-equals-goal, a new world with the same coordinates, direct City flood, a hostile destroying a bridge before a later follower moves, and exact Home delivery across all three troop castes.

## Work measured on the host

| Fixture | A7F | A80 |
| --- | ---: | ---: |
| Water goal on 96×96, queue expansions | 9,216 | 0 |
| First accepted goal on the same terrain | 9,215 | 9,215 |
| Same accepted goal again | 9,215 | 0 |
| Same goal after a second cell becomes water | Uncached | 9,214 |
| Three further cells become water before movement | Previous active gradient stayed stale | 9,211 in one search |
| Four peaceful ticks, 160 buildings, 40 staffed towers | 640 building visits and 1,120 target-slot visits | 56 hostile checks, 0 building visits, 0 target-slot visits |

After digging (4,3) between (3,3) and (6,3), the alternate opening at (4,1) gave distance 7. One search expanded 31 cells. The army took the northern detour. On a new accepted target, A80 also clears visited bytes and replays the queue into the published field. These counters measure queue work and simulation visits. Physical hardware timing and FPS were not measured.

Defense health, effect count, coordinates, order and RNG matched the baseline. With one hostile at one warrior, the first tower reduced it to zero, all 20 eligible towers still hit slot zero, and the next tick retired it. With a second hostile, slot one retained 50 warriors on the first tick and had 30 on the second, with 40 total effects. A hostile left alive at zero by the garrison before defense still drew a tower splash, with 14 friendly guards left. The RNG state remained 12,345 in all four fixtures, including the peaceful case.

## Cartridge and memory

`../toolchains/arm/usr/bin/arm-none-eabi-size -A ../continuation-baseline/gba/empire-ants.elf build/empire-ants.elf` and `../toolchains/arm/usr/bin/arm-none-eabi-nm -S --size-sort build/empire-ants.elf` gave the following byte counts.

| Allocation | A7F | A80 |
| --- | ---: | ---: |
| ROM bytes | 442,328 | 444,480 |
| .text | 438,680 | 440,832 |
| .data | 3,648 | 3,648 |
| .bss | 20,504 | 20,504 |
| .ewram | 250,432 | 250,432 |
| gen_scratch | 38,400 | 38,400 |
| independent nest queue bq | 24,576 | 24,576 |

Three new one-byte symbols occupy ordinary RAM at 0x03001ff8–0x03001ffa. The linked section size remained constant. The scratch union is at 0x02010840. Candidate work uses 24,576 queue bytes and 12,288 visited bytes within it. The independent queue is at 0x02019e40. The shared field remains 24,576 bytes, with 128 columns and full 16-bit distances.

`sha256sum ../continuation-baseline/gba/empire-ants.{gba,elf} build/empire-ants.{gba,elf} ../baseline/gba/linked-core.so` produced these local artifact hashes.

| Artifact | SHA-256 |
| --- | --- |
| A7F ROM | `21a89b382b1f745d5e2c67c5ef2b11c32f107e741d83756decb8be876b97cd7b` |
| A7F ELF | `3f59933e52a3c120b4ada9de3a2202e993f8fea0aa42ed8f6c8a441662e7b91b` |
| A80 ROM | `c39b01799c343bf4522795791441c87e86243a28e4a250a8e3295f92129dfde0` |
| A80 ELF | `bc28fe921c7eb9c3b136f3949388aae3c94945345957f710f23cc37f0773f732` |
| Linked mGBA core | `5e609921f214808ce308d5a0f8008f0d94d0817cff1be9d02fd6f1b8bd310abd` |

The source diff changes the matching build identifier in multiplayer code. The existing packet shape, save serializers, 56 missions, controls and content assets are preserved. Publication, exact-commit hosted results and release packaging are separate from these local measurements.

## Final-review fixture follow-up

Starting at `973b4b4b6a7eb45025d968de7d2edd5cd2da2e34`, the denial
fixture also advances the production army scheduler before retrying. For
water and disconnected dry land in Empire and City, both saved cursor
roles leave the live army in slot 1 at (2,3) through tick 0. It reaches
its original destination (3,3) on tick 1, its first eligible movement
tick. The fixture still compares all army and field bytes immediately
after denial, checks the two saved cursors and completes the retry.

`python3 tools/test_army_routes.py` exited 0 with this output.

```text
water
isolated
rivals
shores
home
dig detour: 31 expansions; distance 3 -> 7
dig
bridges
flood
distance
96x96 expansions: water 0; first goal 9215; repeat 0; edit 9214; three edits 9211
reuse
1 hostile(s), two ticks: warriors 0/0, effects 20, RNG 12345
2 hostile(s), two ticks: warriors 0/30, effects 40, RNG 12345
live zero after garrison: 14 guards, tower splash on slot 0, RNG 12345
defense
peace: 56 gate checks, 0 buildings, 0 target slots, 0 effects, RNG 12345
peace
interrupted
reset
empty-flood
adjacent-home
```

The staged whitespace check also exited 0. This follow-up changed the
host fixture and documentation. It used the earlier cartridge results
and warning comparison, which recorded zero changes across 61 messages.
