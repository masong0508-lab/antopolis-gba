# World generation throughput — GBA

Baseline: `aa9bf03df9dba25277de5bad2e775de750a7e815`. This pass is limited to deterministic world initialization; no mission, artwork, save data, control, RNG or multiplayer rule change.

Collect the first sixteen authored food centers during the initial scan; only the seventeenth triggers the previous sector-prioritized dense selection. The dense branch keeps identical row-major order and duplicate handling. The original and candidate functions were compiled in a focused native harness: 8,880 world comparisons matched the selected coordinates, count and untouched output slots. A 96×96 sparse fixture fell from 18,432 to 9,216 cell reads.

The native fixture deliberately reproduces the old work count before validating the new output. These are operation counts, not physical hardware FPS or elapsed time. All existing regression and emulator checks remain mandatory. Hosted preflight applies the candidate patch and verifies its complete git tree before building and running the existing test suite. Production source is published to main only after those preflight checks pass.
