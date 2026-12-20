# BIP14: See the route before changing the land

- Extend the brute-force crossing test to verify both route halves leave the nominated
  tile through legal edges and sum to the predicted shortest route.
- Add native input assertions for a violet proposed route and numerical length,
  selectable without a terrain edit; reveal, hide, and reveal the same pixels.
- Render both independent arms using strictly decreasing home/red distances.
  Keep nearby counters and colors distinct from the authored cyan route.
- Cache each preview axis's projected centers using the existing sampling spans.
  Exhaustively compare the cached coordinates with the prior division formula.
- Rebuild and retest the editor against fixture SRAM and stock mGBA,
  check linked play and preserve the compatibility stamp and source history.
