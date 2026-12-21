# Do not clear already-hidden ANT EYE sprites
Once prepared, shadow OAM has a known visible prefix. Clear only its
newly retired slots, not all remaining slots each frame. Entering after
a different mode conservatively clears the tail before incremental updates.
The affine words and full hardware upload are unchanged.
