# Round 7: three new hand-made maps (2026-12-19)

Revision: the commit that adds this file.

- `tools/hand_maps.py` draws HOURGLASS, THE SPIRAL and POND HOP (32x32).
  `src/maps.h` is regenerated from it.
- Map numbers: 0-3 styles, 4-6 the first hand maps, 7 INFINITE, 8 MY MAP,
  9-11 the new hand maps. `map_step()` walks the menu in the order
  styles, all hand maps, INFINITE, MY MAP (NEW GAME, ANT CITY setup, link).
- `MP_BUILD` 0xA80 -> 0xA81 (the shared map list changed).
- `tools/test_hand_maps.py` (in `make test`): all 6 hand maps have a route
  between nests and 5-6 reachable berries each.
- mGBA libretro core, local clang ROM: NEW GAME map order with RIGHT was
  0,1,2,3,4,5,6,9,10,11,7,8,0 and LEFT from MEADOW went 8, 7. Starting each
  new map gave 0 height mismatches against `maps.h` and nests at the painted
  Y and R squares; each game then ran 60 seconds (a perk choice appeared on
  THE SPIRAL). Menu name width checked on screen (POND HOP fits).
- Not measured: real hardware FPS; link play between two consoles.
