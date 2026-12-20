# BIP 25: skip the tail beyond the ANT.EYE scenery cone

Across a fixed map row, the integer projected depth and side coordinates
advance in exact steps. Near, far, left and right bounds intersect in one
contiguous cell interval. Keep the existing conservative four-cell skip to
find the interval's start. After the first accepted cell, no more group
checks are needed; after the first rejected cell, end the row. Food search,
object order, foliage anchors and projected pixels stay the same.

The host geometry proof now also checks that the cone cannot re-enter
on any covered row (all 256 headings, 24 camera positions, 33 rows each).
In mGBA, 6,144 OAM bytes and 24 food-compass bytes stayed identical across
six matched scenes. Each measured sprite pass saved 441–4,217 guest
cycles (1.00–6.15%). This is not an overall FPS or hardware measurement.

This trades 208 bytes of IWRAM code for the cheaper traversal. The final
release still leaves 6,304 bytes below its fast-memory stack top. The
standalone cartridge also passed orbit, food, scent, affine, mixed-BIP24
Chase, and cold-save checks. Link rules and save format did not change.
