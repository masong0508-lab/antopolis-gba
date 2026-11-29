# Antopolis branch history audit

## Findings

Every published GBA and GBC development branch is represented on its repository's `main` as of the audited heads. No outstanding branch integration or missing branch-specific path was found.

| Repository | Audited `main` | Published development branches | Tips in `main` history | Exact whole-tree matches on `main` |
| --- | --- | ---: | ---: | ---: |
| antopolis-gba | `9aaae6282cd6365ae57c781efc921a84e0934e6d` | 43 | 22 | 21 |
| antopolis-gbc | `64315c37d41d7dea5c1a63610b919c84b7bb0a99` | 36 | 19 | 17 |

Live `git ls-remote --heads origin` output matched every local remote-tracking ref by name and SHA, including both `main` refs. For each branch tip outside `main` ancestry, the first first-parent commit after the merge base has the same full tree ID as the branch tip, and its own first parent is that merge base. This proves the entire branch snapshot landed at that point, including tests, docs, assets, and CI files. All changed paths present at the branch tip were also present in the current `main` tree.

Most ancestry-merged branches also match all their changed paths at the integration commit. I reviewed differences for indirect integrations. On GBA, the ANT EYE object-budget merge incorporates both fire lifecycle and growth accounting. It adds fire logic while retaining the growth code and increments the shared wire revision for both. The continuous-controls merge incorporates wide-budget accounting and updates input repeat logic and the revision again. Current `Makefile` still runs the fire, growth-accounting, and budget-range regressions. On GBC, the continuous cursor merge includes diagonal food guidance. The precomputed rays merge keeps the banked perspective table and its 175-entry check while replacing per-ray arithmetic with an equivalent precomputed table verified against 640 original direction values. It also includes direct-food prioritization. In the remaining differing paths at those merges, the differences are documentation or added test and build entries.

This was a history and content audit. It does not establish current gameplay behavior or build status.

## GBA exact tree matches

| Branch | Branch tip | First-parent main commit | Shared tree ID prefix |
| --- | --- | --- | --- |
| feature/guided-and-survival-setup-20261122 | b6d5953 | aae02fe | ee879c8eafc1 |
| fix/ant-eye-live-terrain | 07f7205 | 54e0afe | ba7a7e3ac1ad |
| fix/ant-eye-mission-outcomes | 99bbb47 | 9412119 | a4a6b1559ff2 |
| fix/ant-eye-navigation-goals | 2f32916 | 5c58e47 | 6eb0169dd257 |
| fix/map-maker-resize-queen-overlap-20261122 | dcc0ca9 | 0e16b23 | 09e9e3d62695 |
| fix/practice-queen-damage-20261122 | 899cff9 | 0b097e2 | 82c6d81486c4 |
| improve/battle-pixel-pairs-worker-refs-20261124 | c570e49 | 589348f | bd7c14586dd3 |
| improve/bonus-campaign-usability-20261122 | e7922b4 | 466bc9e | 731c203144ce |
| improve/chase-compass-target-20261123 | 7b54e06 | 34fd503 | fd4eee51afca |
| improve/empire-worker-balance-20261123 | f807e43 | ff1d640 | 51960d06238d |
| improve/empire-worker-routes-20261123 | c37c04a | ff59d01 | 451973c6dce9 |
| improve/live-mission-progress-20261122 | ec8ca64 | 3935975 | c157748ef17d |
| improve/map-maker-painted-food-20261121 | eb01273 | 904ebf7 | 063a157c612c |
| improve/mapmaker-spatial-food-patches-20261121 | 6b42748 | 647d519 | 447f4562cb67 |
| improve/mission-completion-clarity-20261122 | 5b382f5 | fccdf84 | 0bec1e3e769f |
| improve/mission-navigation-20261122 | fba3e1c | e6a75c4 | 688be5e469ab |
| improve/mission-options-state-20261122 | cf2224d | 009c80e | accf4c0ad806 |
| improve/starter-food-reliability-20261121 | 96a2c65 | e6cc618 | cae1d0aeba70 |
| improve/terrain-safety-feedback-20261121 | 1cb605d | e75bffb | d8ba10d22e40 |
| improve/zone-expansion-batched-render-20261123 | 70fabd0 | 86de9ef | 20408046db2f |
| optimize/map-editor-menu-recount-20261122 | b99f328 | 38b14c3 | bcc4cebb76c2 |

## GBA branch tips in main history

| Branch | Branch tip | First main commit containing it | Changed paths differing at integration |
| --- | --- | --- | --- |
| improve/ant-render-scale-gait-20261127 | e91c4da | a6d8070 | — |
| improve/battle-live-workload-20261124 | eb85142 | 297faba | — |
| improve/battle-render-survivors-20261126 | 02bbf44 | 6b5bc82 | — |
| improve/campaign-mode-progress-20261127 | 3256c49 | 8cfc408 | — |
| improve/campaign-mode-shortcut-20261126 | 19c3f0d | fa9b469 | — |
| improve/city-emergency-navigation-20261127 | e76c954 | c89df2a | — |
| improve/city-fire-lifecycle-20261127 | 0b8df42 | 5a8fe22 | Makefile, README.md |
| improve/city-growth-accounting-20261127 | 2c869fe | 5a8fe22 | Makefile, README.md, src/city.c, src/mp.c |
| improve/city-simulation-render-throughput-20261127 | 7ed67f3 | 02d459c | — |
| improve/city-tunnel-access-20261127 | 8205854 | 4a02c50 | — |
| improve/city-wide-budget-20261127 | 2bb000a | a7cfd78 | Makefile, README.md, src/city.c, src/mp.c |
| improve/classic-defense-hatching-20261126 | b30fcdc | 55f937c | — |
| improve/colony-growth-rewards-20261126 | 9815ff2 | 18bf2a0 | — |
| improve/colony-target-hold-20261127 | 1eb164c | 9ab2cd0 | — |
| improve/continuous-map-controls-20261127 | fc300ef | a7cfd78 | — |
| improve/eye-axial-ant-animation-20261127 | 78cdfd8 | e2cc975 | — |
| improve/eye-near-object-budget-20261127 | 4bb9f30 | 5a8fe22 | — |
| improve/foraging-priority-20261126 | 02f6d36 | 9fa9c56 | — |
| improve/full-distance-colony-routing-20261127 | a3b1b4d | b6497d8 | — |
| improve/large-render-city-optimization-20261127 | 817e429 | 9f909eb | — |
| improve/map-window-safety-20261128 | e47ef3c | 9aaae62 | — |
| improve/reachable-colony-routing-20261126 | f74b52c | 25bd12f | — |

## GBC exact tree matches

| Branch | Branch tip | First-parent main commit | Shared tree ID prefix |
| --- | --- | --- | --- |
| feature/title-quickstart-and-help-pages-20261122 | 8242483 | 12c10ce | 9e87e9ac6f85 |
| fix/ant-eye-pilot-input | 1867790 | 26b8078 | d55e30a63b70 |
| fix/practice-queen-feedback-20261122 | 88f3f74 | 65d07b6 | 64e93a6de9fe |
| fix/practice-queen-survival | 9c02fb0 | a5bc412 | fce7c712b61d |
| fix/validated-sram-world-coordinates-20261122 | 3c99a62 | 3e0b811 | 43b1005480e7 |
| improve/carrier-home-priority-20261123 | f256a5c | ad4f38e | 73a6e50ee860 |
| improve/carry-sprite-immediate-20261124 | 74d57a9 | 239707e | 5b2c946ea66e |
| improve/colony-nest-shortcuts-20261122 | 5847a19 | ce4a6a2 | c445652062f5 |
| improve/eye-diagonal-food-lookahead-20261123 | a155bb0 | 1be02c9 | 198c9a6aef4e |
| improve/eye-food-here-20261122 | 2505487 | 1faaea3 | 6f350cd92635 |
| improve/forager-food-priority-20261123 | f9233af | 9be3a24 | 973f35b5e116 |
| improve/homeward-compass-20261122 | 894ddb6 | 02eceb8 | 6f8761fdf171 |
| improve/scout-guidance-colony-milestones-20261122 | c36968d | ac95cd0 | 2594fce6ead7 |
| improve/soldier-home-defense-20261123 | 40f359f | b0fc9a5 | 924071c3e7d8 |
| improve/terrain-safety-feedback-20261121 | a9e516c | 64138cf | a82db18f1ebb |
| optimize/ant-eye-occupancy-delta-20261122 | 5fd6354 | b98c01d | 40619ee83eb0 |
| optimize/palette-bank-space | 42759e1 | 7638722 | 9d0979bbd45e |

## GBC branch tips in main history

| Branch | Branch tip | First main commit containing it | Changed paths differing at integration |
| --- | --- | --- | --- |
| improve/ant-eye-accurate-compass-20261127 | a85e501 | 6f79dec | — |
| improve/banked-eye-rendering-pass-20261127 | 9577cfc | 3c1e574 | — |
| improve/colony-hatching-20261126 | 4ee1081 | 2c37a1f | — |
| improve/colony-target-hold-20261127 | 346e935 | d4a4813 | — |
| improve/continuous-ant-eye-input-20261126 | b48c83b | e6a0eb7 | — |
| improve/continuous-colony-cursor-20261127 | f9edc77 | d44924d | — |
| improve/early-queen-defense-20261124 | 04023e8 | 38ce6cd | — |
| improve/eye-diagonal-food-20261127 | 1377538 | d44924d | README.md |
| improve/eye-food-route-feedback-20261126 | b97dc4d | 3704302 | — |
| improve/eye-food-scan-shortcut-20261127 | 3a160ef | 2560ec5 | — |
| improve/eye-home-distance-20261126 | 23b5900 | 8dea6b6 | — |
| improve/eye-home-guidance-20261126 | 3a3a35d | 9db2d7c | — |
| improve/eye-perspective-rom-table-20261127 | 6b0e147 | 2d7f6ba | README.md, src/eye_render.c, tools/test_eye_occupancy_integration.py |
| improve/eye-prefer-direct-food-20261127 | aa5fe0f | 2d7f6ba | README.md |
| improve/eye-visible-food-carriers-20261127 | 6d74042 | 27acd00 | — |
| improve/food-guidance-throughput-20261128 | 42e3e99 | 64315c3 | — |
| improve/precomputed-eye-ray-directions-20261127 | fe8fddd | 2d7f6ba | — |
| improve/ray-palette-occupancy-throughput-20261127 | 1a92db3 | c019ebd | — |
| improve/stable-eye-sweep-camera-20261127 | 7bfe18e | df8a959 | — |
