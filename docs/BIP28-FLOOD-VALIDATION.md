# BIP 28: validate the flood footprint
A flood that cannot lower a tile gives NO LAND TO FLOOD and does not
consume AP, advance the lesson/results counters or paint unchanged
terrain. Successful floods still lower their clipped footprint, retain
berries above water, protect nests, and update routing and floor cells.
Weather, save layout and terrain editing are unchanged. Link players
must use matching BIP28 cartridges to keep AP and lesson state in sync.

`tools/test_player_flood_rom.py` boots the GBA cartridge, starts a valid
authored MY MAP and uses the real L button. It checks repeated lowering,
a submerged berry patch and a failed flood on already-submerged land,
using read-only RAM snapshots and the exact matching ELF.
