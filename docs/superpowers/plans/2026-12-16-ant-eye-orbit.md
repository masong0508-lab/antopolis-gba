# GBA ANT EYE chase camera
1. Host test pure camera input and coordinate helpers: orbit input does not move or steer, wrap the heading, tap Select still switches, first-person is passthrough, ground and sprite projection agree. Run red then green.
2. In solo ANT EYE, render the pilot using the ordinary depth-sorted sprite path. Select+Left/Right orbits; moving recenters. Keep simulation, link path, and overhead view unchanged. Store original/chase choice in an independent SRAM record without changing the old option blocks.
3. Build the actual ROM. Emulator: enter ANT EYE; verify the pilot and camera change with fixed pilot location and heading; exercise first-person fallback, carry and deliver food. Run existing host checks and affected linked/solo routes.
