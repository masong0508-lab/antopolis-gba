# Round 6 emulator checks (2026-12-19)

Revision: the commit that adds this file. No game code changed in this
round on the GBA side; ROM built from c318e58 with the local clang build and
run in the mGBA libretro core.

- **City rain:** Antverse unlocked in SRAM, NEW ANTVERSE started, fires
  written into the city fire table, then RAIN cast from the build menu.
  After the cast every fire was out (fire count 0) and the fire tiles were
  gone. The BG0 and BG2 maps after the partial redraw matched a full redraw
  entry for entry (0 differences).
- **Empire battle after Map Maker undo:** painted 4 strokes, undid 2,
  redid 1 (history used/count/position 1524/4/4, then 1906/5/2, then
  1906/5/3), quit, entered Empire, formed an army and attacked the nearest
  rival. The pixel battle ran with 48 fighters ("YOU 9 vs 39 RED"), ended in
  DEFEAT after about 720 frames and returned to the map normally. The battle
  and the Map Maker history share memory; neither broke the other.
- Not measured: real hardware FPS; link play between two consoles.
