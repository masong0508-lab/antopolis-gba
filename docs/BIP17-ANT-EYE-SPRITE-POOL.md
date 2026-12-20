# BIP 17: ANT.EYE sprite-pool footprint

Each of 80 live entries now stores its signed depth and side coordinate,
sprite class and flags, and the one-byte world-anchored foliage phase. Two
temporary 32-bit position fields are no longer kept after projection.
The ARM7 link map shows the EWRAM pool shrinking from 1,280 to 640 bytes;
priority, culling, accepted sprites and equal-depth tie order stay the same.

The per-object scale selector replaces up to four midpoint search steps with
one guarded lookup in 456 ROM bytes. All 16,385 old scale results agree with
the production table, including saturation and ties. An independent dense
pool test retains nearer food and foliage, preserves creatures/nests, and
exhaustively checks the foliage phase on all 9,216 cells of the largest map.

The full host suite passed. Two mGBA systems passed both cameras, three
overhead/ANT.EYE transitions per port, 1,408 actual and shadow OAM matrix
checks, linked DUAL VIEW role swap/exit, and exact Map Maker save bytes.
In a matched authored Moat sample, first-person terrain, ants/food, packed OAM,
and all 38,400 pixels agree with BIP16. The other camera in that replay
did not receive the same underlying state and is not a pixel parity claim.
No changes to the maps, saves, controls, protocol or textures, and no
physical-device FPS claim.
