# BIP 19: ANT.EYE live shoreline repaint

The normal 64×64 camera page is unchanged from BIP 18. This pass improves
a different path: quick live updates after terrain changes or construction.
Dirty spans now handle boundary bytes separately and commit complete packed
pairs in one unchanged-aware halfword write. The short patch routine
runs from IWRAM. Out-of-view changes can still refresh a cardinal shore;
no unchanged neighboring tile is overwritten.

On mGBA, the production patch work took these guest cycles with the
screen blanked to isolate the operation:

| Case | BIP 18 | BIP 19 |
|---|---:|---:|
| One interior edit, even page origin | 3,690 | 2,204 |
| One interior edit, odd page origin | 3,690 | 2,205 |
| One edit on the map boundary | 3,455 | 1,953 |
| Sparse earthquake patch clipped to view | 14,169 | 10,484 |
| Full terrain patch, mid-map | 36,961 | 26,969 |
| Terrain patch clipped at far map edge | 30,222 | 21,780 |

All 24,576 tile bytes match BIP 18 and a fresh rebuild in both ROMs.
Existing host tests retained exact neighboring bytes and save behavior.
The playable cartridge passed 33 linked terrain/shore changes including
pilot flooding and re-entry; DUAL VIEW role swap/exit, both BIP18/19
mixed GBA host roles, the tall Map Maker SRAM roundtrip, and 1,408
exact OAM-matrix checks also passed. The new routine costs 408 IWRAM
bytes net in the local GCC build, with 7,296 bytes remaining below the
stack top. EWRAM remains unchanged. No physical FPS or cable claim.

To reproduce the six timing and exact-page comparisons:
`python3 tools/test_eye_live_patch_cycles.py <bip18-source> . <mgba-link-core> <output>`.
