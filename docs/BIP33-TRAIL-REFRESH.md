# BIP33: update only changed trail tiles
The classic map's periodic two-row update now preserves existing nest
and berry decorations and updates only visible trail transitions.
World generation, window scrolling, explicit food edits, and terrain
damage still run the full decoration resolver. The renderer preserves
scent thresholds and the hide-trails option, and is shared by solo and
linked classic overhead maps. No save, simulation, or link change.
