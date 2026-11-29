# Map window bounds and redraw pass
Baseline 02d459cb3e9dddffdbe94a0cbf974a3fb421857f; all 42 previous PRs represented on main; prior main native/build/link checks green.
- Guard terrain/decor/Empire reads by actual world bounds and current ring visibility. Clear padding with existing ocean tile and no decor; never read row 96.
- Update the 32x32 ring by exact rectangular difference, including diagonal and distant jumps. Rebuild deterministic padding on mode entry; don't alter valid-world art, physics, saves, maps or camera controls.
- Compile shipping map draw/window functions in host regression with 16,200 camera moves over 81 rectangular map sizes and both classic and Empire drawing modes. Compare all 1024 tiles of both layers to full rebuild and assert exact draw budget. Retain all previous regression/emulator tests.
