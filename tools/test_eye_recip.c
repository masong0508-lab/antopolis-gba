/* eye_div (one library divide, then exact multiplies) must equal C division for every depth ANT EYE can produce and
   every numerator it divides: 251658 (scale), 192 * side, and the two
   ground-line constants of eye_ground_screen_y, plus a wide random sweep. */
#include <stdio.h>
#include <stdlib.h>
#include "../src/eye_recip.h"
#include "../src/eye_orbit.h"
static int check(int32_t n, int32_t d) {
  if (eye_div(n, d) != n / d) { printf("FAIL: %ld / %ld gave %ld, not %ld\n", (long)n, (long)d, (long)eye_div(n, d), (long)(n / d)); return 1; }
  return 0;
}
int main(void) {
  int32_t d, sd, i;
  unsigned long long checks = 0;
  for (d = EYE_RCP_LO; d <= EYE_RCP_HI; d++) {
    if (check(251658, d) || check(251658 * 3 / 2, d) || check(8064, d) || check(32256, d)) return 1;
    if (64 + eye_div(8064, d) != eye_ground_screen_y(d, 0) || 42 + eye_div(32256, d) != eye_ground_screen_y(d, 1)) {
      printf("FAIL: ground line differs at depth %ld\n", (long)d); return 1; }
    for (sd = -(d * 3 / 2 + 256); sd <= d * 3 / 2 + 256; sd++) if (check(192 * sd, d)) return 1;
    for (i = 0; i < 400; i++) { int32_t n = (int32_t)(((unsigned)rand() << 7 ^ (unsigned)rand()) % (1u << 22)); if (check(n, d) || check(-n, d)) return 1; }
    if (check((1 << 22) - 1, d) || check(-((1 << 22) - 1), d)) return 1;
    checks += 4 + 2 * (d * 3 / 2 + 256) + 1 + 802;
  }
  printf("eye reciprocal division: %llu divisions exact PASS\n", checks);
  return 0;
}
