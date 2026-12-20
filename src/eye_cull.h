#ifndef EYE_CULL_H
#define EYE_CULL_H
#include <stdint.h>
/* ANT EYE scenery: whole-cell view test, done before any per-cell decoration work.
   dc and sdc are the depth and side offset of the CELL CENTRE, in 1/256 cells,
   computed exactly like eo_add ((dx * cs + dy * sn) >> 8 with |cs|, |sn| <= 256).
   Any point of the cell lies within 128 of the centre on both axes, so its depth
   and side differ by at most (128 * (|cs| + |sn|)) >> 8 <= 181, plus 2 for the
   two floor shifts: 184 is a safe bound. This returns 0 only when NO point of the
   cell can pass eo_add's own checks (200 <= d <= 16 * 256 and
   |sd| <= d * 3 / 2 + 256), so skipping that cell never removes a visible sprite. */
#define EYE_CELL_SLACK 184
/* Berries and scenery are looked for this many cells around the viewer, the same
   16-cell reach that ants, nests and every other ANT EYE sprite already have. */
#define EYE_SCAN_R 16
static inline uint8_t eye_in_view_slack(int32_t dc, int32_t sdc, int32_t slack) {
  int32_t near_d = dc + slack;
  // Fold the two depth limits into an unsigned range test. The depth
  // accepted by this gate is positive, so water/land side clipping
  // can use the cheaper nonnegative half shift, without signed bias.
  if ((uint32_t)(near_d - 200) > (uint32_t)(16 * 256 + 2 * slack - 200)) return 0;
  int32_t cone = (near_d * 3 >> 1) + 257 + slack;
  return (uint32_t)(sdc + cone) <= (uint32_t)(cone * 2);
}
static inline uint8_t eye_cell_in_view(int32_t dc, int32_t sdc) { return eye_in_view_slack(dc, sdc, EYE_CELL_SLACK); }
/* A run of four cells along x, tested at its middle (1.5 cells from the first
   centre). Each cell centre is within 1.5 * 256 = 384 of the middle on both axes,
   plus 4 for floor rounding, so with slack 184 + 388 a skipped run holds only
   cells that eye_cell_in_view would skip too (checked by tools/test_eye_cull.c). */
#define EYE_RUN_SLACK (EYE_CELL_SLACK + 388)
static inline uint8_t eye_run_in_view(int32_t dc, int32_t sdc) { return eye_in_view_slack(dc, sdc, EYE_RUN_SLACK); }
#endif
