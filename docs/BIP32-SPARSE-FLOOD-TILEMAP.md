# BIP32: repaint only damaged overhead tiles
Disasters and paid floods reuse their measured dirty cells to repaint
only valid cells whose ground, berry, or cardinal edge can change.
One changed isolated tile needs at most five overhead tile paints;
fully dense damage, shoreline clipping, and 5x5 floods still refresh
every affected edge. 3D cache, random draws, damage, routes, AP, save
and multiplayer rules do not change.
