# BIP 24: faster ANT.EYE scenery culling

The foreground sprite pass still scans the same food and decoration
tiles in the same order. The native ARM path now keeps the bounded scan
counters at word width, reuses pointers to the active height/food rows,
and checks the near/far view range and the symmetric side range with
unsigned comparisons. The camera keeps the exact old cone, footprint,
sprited geometry, compass food target and sprite priority.

A host regression compares 348,180 boundary cases against the old
cone formula, in addition to the existing 256-heading placement proof.
The native mGBA regression compares all 6,144 sprite bytes and 24
food-compass bytes across six matched scenes, including left and bottom
map boundaries, carried food, and the original and chase cameras. The
scenes saved 505–1,432 guest cycles each (0.48–2.42%). This measures a
sprite renderer pass, not overall FPS or physical hardware speed.
