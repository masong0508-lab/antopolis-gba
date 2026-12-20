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
static int original_cull(int32_t dc, int32_t side, int32_t slack) {
  int32_t near_d = dc + slack;
  if (side < 0) side = -side;
  if (near_d < 200 || dc - slack > 16 * 256) return 0;
  return side - slack <= near_d * 3 / 2 + 257;
}
static int same_cone(void) {
  for (int32_t d = -8704; d <= 8704; ++d)
    for (int32_t slack = EYE_CELL_SLACK; slack <= EYE_RUN_SLACK; slack += EYE_RUN_SLACK-EYE_CELL_SLACK) {
      int32_t bound = (d + slack) * 3 / 2 + slack + 257;
      for (int32_t off = -2; off <= 2; ++off)
        for (int dir = -1; dir <= 1; dir += 2) {
          int32_t side = dir * (bound + off);
          if (eye_in_view_slack(d, side, slack) != original_cull(d, side, slack)) return 0;
        }
    }
  return 1;
}
int main(void) {
  if (!same_cone()) { puts("FAIL: fast cone differs at one of 348,180 edge cases"); return 1; }
  puts("Fast cone matches the original across 348,180 depth/edge cases");
  long cells = 0, culled = 0, runs = 0;
  int a, cam, gx, gy, r;
  for (a = 0; a < 256; a++) {
    int32_t cs = (int32_t)lround(256.0 * cos(a * 6.283185307179586 / 256.0));
    int32_t sn = (int32_t)lround(256.0 * sin(a * 6.283185307179586 / 256.0));
    for (cam = 0; cam < 24; cam++) {
      int32_t ux = 40 * 256 + (cam * 89) % 256, uy = 40 * 256 + (cam * 157) % 256;
      for (gy = 40 - EYE_SCAN_R; gy <= 40 + EYE_SCAN_R; gy++) {
        int inside = 0, exited = 0;
        for (gx = 40 - EYE_SCAN_R; gx <= 40 + EYE_SCAN_R; gx++) {
          int32_t cdx = gx * 256 + 128 - ux, cdy = gy * 256 + 128 - uy;
          int in = eye_cell_in_view((cdx * cs + cdy * sn) >> 8, (-cdx * sn + cdy * cs) >> 8);
          cells++;
          if (in && exited) { printf("FAIL: cone re-entered at %d,%d\n", gx, gy); return 1; }
          if (in) inside = 1; else if (inside) exited = 1;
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
  }
  if (culled * 3 < cells) { printf("FAIL: only %ld of %ld cells skipped\n", culled, cells); return 1; }
  if (runs * 4 < cells) { printf("FAIL: only %ld four-cell runs skipped\n", runs); return 1; }
  printf("eye cull: %ld of %ld window cells and %ld four-cell runs skipped, none visible PASS\n", culled, cells, runs);
  return 0;
}
