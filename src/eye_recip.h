#ifndef EYE_RECIP_H
#define EYE_RECIP_H
/* ANT EYE divides by an object's depth d (200..4096, 1/256 cells) three times per
   sprite. The GBA has no divide instruction, so eye_rcp() reads floor(2^23 / d)
   from a 16-bit table and eye_div() turns each of the three into a multiply.

   r = floor(2^23 / d) is never above the true reciprocal, so the first guess
   q = (|n| * r) >> 23 is never above |n| / d, and it is short by less than
   |n| / 2^23 + 1 < 2 for |n| < 2^22. Two "one more?" steps make it exact.
   tools/test_eye_recip.c checks every depth and every numerator ANT EYE uses.
   (The table is 7.8 KB; the exact 32-bit table it replaced was 15.6 KB.) */
#include <stdint.h>
#define EYE_RCP_LO 200
#define EYE_RCP_HI 4096
#include "eye_recip_table.h"
static inline uint32_t eye_rcp(int32_t d) { return EYE_RCP[d - EYE_RCP_LO]; }
/* n / d exactly as C divides (toward zero), for EYE_RCP_LO <= d <= EYE_RCP_HI, |n| < 2^22, r = eye_rcp(d). */
static inline int32_t eye_div_r(int32_t n, int32_t d, uint32_t r) {
  uint32_t a = (uint32_t)(n < 0 ? -n : n), q = (uint32_t)(((uint64_t)a * r) >> 23);
  if ((q + 1u) * (uint32_t)d <= a) { q++; if ((q + 1u) * (uint32_t)d <= a) q++; }
  return n < 0 ? -(int32_t)q : (int32_t)q;
}
static inline int32_t eye_div(int32_t n, int32_t d) { return eye_div_r(n, d, eye_rcp(d)); }
#endif
