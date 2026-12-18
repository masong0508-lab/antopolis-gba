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
static inline uint8_t eye_cell_in_view(int32_t dc, int32_t sdc) {
  int32_t near_d = dc + EYE_CELL_SLACK, side = sdc < 0 ? -sdc : sdc;
  if (near_d < 200 || dc - EYE_CELL_SLACK > 16 * 256) return 0;
  if (side - EYE_CELL_SLACK > near_d * 3 / 2 + 257) return 0;
  return 1;
}
#endif
