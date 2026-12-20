# BIP 21: live terrain tiles and edge recentering

ANT.EYE edits and weather still repaint actual live terrain, including shore
neighbors and nest-apron flooding. The small tile selector now stays in IWRAM;
its four-value material phase and bounded modulo-11 predicate no longer call
ARM division routines. The full 64×64 affine map now computes the original
periodic meadow once per exterior row and writes the four identical stretches.
No simulated terrain, rules, assets, controls, save data or link ID changed.

## Matched game-clock probes

Real production functions in mGBA, display blanked for isolated CPU measurement.
Six live patch cases preserve all 24,576 emitted tile bytes and agree with
full rebuilds. An independent host oracle covers 327,680 tile combinations
and the existing host tests cover edits, packed neighbors and 81 world sizes.

| Live patch | BIP 20 | BIP 21 |
|---|---:|---:|
| Single patch, even origin | 2,204 | 977 |
| Single patch, odd origin | 2,205 | 978 |
| Edge single patch | 1,953 | 1,018 |
| Sparse terrain batch | 10,484 | 6,566 |
| Dense terrain batch | 26,969 | 11,449 |
| Clipped outer batch | 21,780 | 10,014 |

Six full recenter pages also match byte-for-byte. Two edge-heavy pages drop
from 193,353 to 186,910 cycles and 138,957 to 118,672. The other four carry
0.06–0.26% overhead. This is a work/cycle comparison, not whole-game FPS.

Actual linked mGBA checks exercised both host roles with BIP 20, live weather
(33 edits across two inputs), recovery and re-entry, chase/first-person orbit,
worker change, berry delivery, and stable held scent. Both 32×96 and 96×96
authored maps cold-loaded BIP 20→21→20 after one edit per map; the final
synthetic SRAM images match the revised saves exactly. No real cartridges
or cable were tested.

Re-run isolated guest timers with:

    python3 tools/test_eye_live_patch_cycles.py <bip20-source> . <mgba-link-core> <out>
    python3 tools/test_eye_floor_recenter_cycles.py <bip20-source> . <mgba-link-core> <out> --outside-rows
