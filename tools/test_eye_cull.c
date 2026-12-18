/* eye_cull.h must never hide a scenery sprite that eo_add would accept.
   Brute force: every facing, many camera spots, every cell in the
   (2 * EYE_SCAN_R + 1) square window, and every decoration offset the cell can produce. */
#include <math.h>
#include <stdio.h>
#include "../src/eye_cull.h"
static int accepts(int32_t dx, int32_t dy, int32_t cs, int32_t sn) {   /* eo_add's own checks */
  int32_t d = (dx * cs + dy * sn) >> 8, sd;
  if (d < 200 || d > 16 * 256) return 0;
  sd = (-dx * sn + dy * cs) >> 8;
  return !(sd > d * 3 / 2 + 256 || sd < -d * 3 / 2 - 256);
}
int main(void) {
  long cells = 0, culled = 0, runs = 0;
  int a, cam, gx, gy, r;
  for (a = 0; a < 256; a++) {
    int32_t cs = (int32_t)lround(256.0 * cos(a * 6.283185307179586 / 256.0));
    int32_t sn = (int32_t)lround(256.0 * sin(a * 6.283185307179586 / 256.0));
    for (cam = 0; cam < 24; cam++) {
      int32_t ux = 40 * 256 + (cam * 89) % 256, uy = 40 * 256 + (cam * 157) % 256;
      for (gy = 40 - EYE_SCAN_R; gy <= 40 + EYE_SCAN_R; gy++) for (gx = 40 - EYE_SCAN_R; gx <= 40 + EYE_SCAN_R; gx++) {
        int32_t cdx = gx * 256 + 128 - ux, cdy = gy * 256 + 128 - uy;
        int in = eye_cell_in_view((cdx * cs + cdy * sn) >> 8, (-cdx * sn + cdy * cs) >> 8);
        cells++;
        /* a run of four cells starting here, tested at its middle exactly as eye_scan_cells does */
        if (!eye_run_in_view((cdx * cs + cdy * sn + cs * 384) >> 8, (-cdx * sn + cdy * cs - sn * 384) >> 8)) {
          int k;
          runs++;
          for (k = 0; k < 4; k++) {
            int32_t kx = cdx + 256 * k;
            if (eye_cell_in_view((kx * cs + cdy * sn) >> 8, (-kx * sn + cdy * cs) >> 8)) {
              printf("FAIL: run at %d,%d skipped visible cell %d at angle %d\n", gx, gy, k, a); return 1; }
          }
        }
        if (in) continue;
        culled++;
        for (r = 0; r < 256; r++) {   /* the exact decoration placement used by eye_render */
          int32_t dx = gx * 256 + 40 + (r & 0x7F) + (r >> 3 & 15) - ux, dy = gy * 256 + 60 + ((r * 7) & 0x7F) - uy;
          if (accepts(dx, dy, cs, sn)) {
            printf("FAIL: angle %d camera %d cell %d,%d offset %d was visible\n", a, cam, gx, gy, r);
            return 1;
          }
        }
        /* and every corner of the cell, for any future placement inside it */
        for (r = 0; r < 4; r++) {
          int32_t dx = gx * 256 + (r & 1 ? 255 : 0) - ux, dy = gy * 256 + (r & 2 ? 255 : 0) - uy;
          if (accepts(dx, dy, cs, sn)) { printf("FAIL: corner %d of %d,%d visible at angle %d\n", r, gx, gy, a); return 1; }
        }
      }
    }
  }
  if (culled * 3 < cells) { printf("FAIL: only %ld of %ld cells skipped\n", culled, cells); return 1; }
  if (runs * 4 < cells) { printf("FAIL: only %ld four-cell runs skipped\n", runs); return 1; }
  printf("eye cull: %ld of %ld window cells and %ld four-cell runs skipped, none visible PASS\n", culled, cells, runs);
  return 0;
}
