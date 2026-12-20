# BIP 22: avoid clearing live ANT.EYE sprites twice

First-person and chase sprite emission writes a fresh attribute 0 per
used slot. Instead of resetting those same slots immediately before
drawing, reset the **unused** tail after drawing. The sole reserved
hole is the carried berry in jaw slot 2, which is explicitly hidden
when not held. The four-stride tail writes only attribute 0, preserving
coordinates, tiles, affine matrix terms and all existing mode transitions.
No save records, link protocol, shared simulation or assets change.

The mGBA guest-timer regression compares all 6,144 OAM bytes across six
matched fixtures (dense first-person, dense chase, held food, shrinking
object count, turning away, and invalid prior OAM with no entities).
All six match exactly. Sprite passes save 1,442–2,126 guest cycles per
fixture (1.55–3.18% of the measured sprite pass). Running the two identical
baselines is a negative control, rejected by the timing assertion.
This is not an overall in-game FPS or physical hardware claim.

Run `python3 tools/test_eye_oam_cycles.py BASE_SOURCE CANDIDATE_SOURCE MGBA_SPLIT_CORE OUT`
with the normal GBA SDK. `tools/linked_smoke.py --legacy-guest` can
check one prior battery-compatible build on the opposite cable side.
