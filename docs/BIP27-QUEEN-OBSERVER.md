# BIP 27: clearer ANT.EYE viewpoint switching

Solo ANT.EYE deliberately includes one non-playable queen-view slot.
That slot now tells the player they are watching the queen and how to
try another viewpoint, instead of reporting that no worker exists (even
with workers alive). Selecting another viewpoint does not inherit the
previous ant's turn acceleration. Selecting when there is nowhere else
to go does not fake a swap or re-center the view. The linked-mode
waiting state is unchanged. No map, food, save or link format changed.

`tools/test_eye_observer_rom.py` enters real solo ANT.EYE, cycles through
the existing worker slots, reads the displayed tilemap at the queen,
cycles back to a living worker, and exits cleanly to the map. It uses
the exact matching cartridge/ELF and a read-only emulator snapshot;
it does not write game RAM to force the viewpoint.
