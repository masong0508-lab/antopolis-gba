# BIP 23: baked ANT.EYE sprite projection constants

The vertical screen row (normal or chase camera) and the unscaled sprite size depend only on depth. Store those exact values in one packed 32-bit ROM word per accepted depth; lateral positioning still uses the same exact reciprocal divide. The table clips screen rows to 127 with the same integer equations as before. Existing sprite sizes, foreground order, haze, jaw cargo, shadows, animations and placement are unchanged. Tradeoff: 15,588 bytes of constant ROM data and no extra RAM. By design, simulation, native-link identifiers and save format are untouched.

The host suite checks exact regeneration for all 3,897 depths. Run python3 tools/test_eye_projection_cycles.py BASE_SOURCE CANDIDATE_SOURCE MGBA_SPLIT_CORE OUT with the GBA SDK to compare exact OAM and guest timing. Six matched probes produced identical 6,144 OAM bytes. Five populated cases saved 102–6,556 guest cycles, up to 4.87%; the empty/poisoned-tail case stayed unchanged. This is sprite-renderer timing, not an entire-game frame-rate claim.

The production ROM separately passed first-/third-person orbit, carried food and scent, affine hardware checks, mixed-BIP22 linked Chase and a cold-open/edit/reopen battery compatibility check. Physical hardware was not tested.
