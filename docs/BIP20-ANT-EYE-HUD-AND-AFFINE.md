# BIP 20: ANT.EYE presentation caching and physical scent cells

- The compass and panel no longer clear or repaint a stable HUD. The
  compass key includes heading, position, active food/enemy signals
  and both nests. A teammate/expedition glyph invalidates the base row
  so it cannot remain when its marker moves or disappears. The panel
  resolves the current hazard first, then compares exactly what it
  would write: health, resources, carrying/worker state, selected
  notice and its colour. Clearing the text layer invalidates both.
- Each of the two HBlank plane buffers reuses its own coefficients
  only when lens, heading, exact camera position and recenter origin
  match. Initial sky and lens transitions reset the applicable key.
  Actor sprites and animation still render; weather edits use the
  live floor page. No camera, terrain, sprite or save format changed.
- Scent feedback tracks the true tile, not a one-byte coordinate hash.
  The first held mark now counts even on a former hash-zero tile;
  different locations no longer suppress each other's feedback.
  One held position still refreshes the scent without replaying feedback.

## Same-source native evidence

Production operations were measured in mGBA with a blanked display to
isolate their work. Cold and changed cases retain a small cache-check
cost; these are not whole-game FPS measurements.

| HUD case | BIP 19 cycles | BIP 20 cycles |
| --- | ---: | ---: |
| First render | 53,473 | 53,688 |
| Unchanged refresh | 53,473 | 3,594 |
| Resource/carry update | 54,306 | 54,504 |
| Turn and hazard update | 47,778 | 48,054 |
| Remove auxiliary glyph | 47,778 | 6,124 |
| Restore after text-layer clear | 47,778 | 48,018 |

| Affine case | BIP 19 cycles | BIP 20 cycles |
| --- | ---: | ---: |
| First-person initial render | 2,827 | 2,893 |
| First-person unchanged | 2,827 | 140 |
| Second buffer's initial render | 2,827 | 2,895 |
| Switch to chase lens | 3,601 | 3,693 |
| Chase unchanged | 3,601 | 142 |
| Recenter origin changed | 3,601 | 3,681 |

All 7,680 HUD bytes and 15,456 affine data bytes matched. Host tests
covered 4,096 compass collisions, 2,048 HUD states, 16,384 affine camera
tables, separate key invalidations and all 12,288 valid scent tiles.
The real ROM passed camera orbit without pilot movement, a worker
switch, food pickup/return, stationary scent without duplicate
feedback, repeated lens entry, 33 linked terrain changes and pilot-flood
recovery, DUAL VIEW role swap and exit, mixed BIP19/20 Spiral
lobbies both directions and exact tall Map Maker battery roundtrips.
The food driver replans only when the live world consumes a target
before arrival; a still-present berry without pickup is a failure.
IWRAM headroom is 7,000 bytes below the stack in the packaged build;
EWRAM is unchanged. No physical frame-rate or cable result.

Reproduce the production-operation timers with
`python3 tools/test_eye_hud_cycles.py <bip19-source> . <mgba-link-core> <out>`
and
`python3 tools/test_eye_affine_cache_cycles.py <bip19-source> . <mgba-link-core> <out>`.
