# Keep the ANT EYE skyline with the world pose
Changing BG0 from the main loop could scroll the skyline to the new yaw
while the floor's affine DMA still used the old one. Pair the panorama
offset with its completed affine table and apply both at VBlank.
First-person and chase-orbit modes use the paired presentation. Linked
and dual views keep ownership of their own BG0 layer.

Native regression: controlled mGBA yaw, forward movement and orbit compare
hardware BG0HOFS with the heading independently decoded from four floor rows.
This is a presentation-correctness check, not a hardware FPS measurement.
