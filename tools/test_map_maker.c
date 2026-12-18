/* Native regression for src/map_maker.h (Map Maker undo/redo, mirror, fill, tools).
   Build: cc -std=c99 -Wall -Wextra -Werror -pedantic tools/test_map_maker.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../src/map_maker.h"

#define S 128
#define MH 96
static uint8_t hgt[MH * S], food[MH * S];
static uint16_t queue[S * MH];
static uint8_t seen[MH * S];
static MMHist hist;
static unsigned fails;
static uint32_t rs = 12345u;
static uint32_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return rs; }

#define CHECK(c, msg) do { if (!(c)) { fails++; printf("FAIL %s (line %d)\n", msg, __LINE__); } } while (0)

typedef struct { uint8_t w, h, nests[4], h_[MH * S], f_[MH * S]; } State;
static State states[64];

static void grab(State *s, uint8_t w, uint8_t h, const uint8_t *nests) {
  uint8_t x, y;
  memset(s, 0, sizeof *s);
  s->w = w; s->h = h; memcpy(s->nests, nests, 4);
  for (y = 0; y < h; y++) for (x = 0; x < w; x++) { s->h_[y * S + x] = hgt[y * S + x]; s->f_[y * S + x] = food[y * S + x]; }
}
static int same(const State *s, uint8_t w, uint8_t h, const uint8_t *nests) {
  uint8_t x, y;
  if (s->w != w || s->h != h || memcmp(s->nests, nests, 4)) return 0;
  for (y = 0; y < h; y++) for (x = 0; x < w; x++)
    if (s->h_[y * S + x] != hgt[y * S + x] || (s->f_[y * S + x] != 0) != (food[y * S + x] != 0)) return 0;
  return 1;
}
static void fill_map(uint8_t w, uint8_t h, int noisy) {
  uint8_t x, y;
  for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
    uint8_t v = noisy ? (uint8_t)(rnd() & 7) : (uint8_t)(((x / 9) + (y / 7)) % 4);
    hgt[y * S + x] = (uint8_t)(v & 3); food[y * S + x] = (uint8_t)(noisy ? (v >> 2) & 1 : (hgt[y * S + x] && (x * y) % 37 == 0));
  }
}
static void scribble(uint8_t w, uint8_t h, const uint8_t *nests) {
  uint8_t k, n = (uint8_t)(1 + rnd() % 40);
  for (k = 0; k < n; k++) mm_apply(hgt, food, S, (uint8_t)(rnd() % w), (uint8_t)(rnd() % h), (uint8_t)(rnd() % 7), nests);
}

static void test_apply(void) {
  uint8_t nests[4] = {4, 4, 20, 20};
  memset(hgt, 2, sizeof hgt); memset(food, 0, sizeof food);
  CHECK(!mm_apply(hgt, food, S, 4, 4, MM_WATER, nests), "nest never becomes water");
  CHECK(hgt[4 * S + 4] == 2, "nest height kept");
  mm_apply(hgt, food, S, 4, 4, MM_BERRY, nests);
  CHECK(!food[4 * S + 4], "nest never holds a berry");
  hgt[5] = 0; mm_apply(hgt, food, S, 5, 0, MM_BERRY, nests);
  CHECK(hgt[5] == 2 && food[5], "berry on water makes grass with a berry");
  mm_apply(hgt, food, S, 5, 0, MM_WATER, nests);
  CHECK(hgt[5] == 0 && !food[5], "water clears berries");
  mm_apply(hgt, food, S, 5, 0, MM_RAISE, nests); CHECK(hgt[5] == 1, "raise water -> sand");
  hgt[6] = 3; CHECK(!mm_apply(hgt, food, S, 6, 0, MM_RAISE, nests), "raise stops at hill");
  hgt[7] = 1; food[7] = 1; mm_apply(hgt, food, S, 7, 0, MM_LOWER, nests);
  CHECK(hgt[7] == 0 && !food[7], "lower to water drops the berry");
  hgt[4 * S + 4] = 1; CHECK(!mm_apply(hgt, food, S, 4, 4, MM_LOWER, nests), "nest never lowered into water");
  CHECK(!mm_apply(hgt, food, S, 7, 0, MM_LOWER, nests), "lower stops at water");
}

static void test_mirror(void) {
  uint8_t ox[4], oy[4], n, w, h, x, y, m, k, j, nx, ny;
  for (w = 32; w <= 96; w = (uint8_t)(w + 8)) for (h = 32; h <= 96; h = (uint8_t)(h + 8))
    for (m = 0; m < MM_MIR_N; m++) for (y = 0; y < h; y += 5) for (x = 0; x < w; x += 3) {
      n = mm_mirror_points(m, x, y, w, h, ox, oy);
      CHECK(n >= 1 && ox[0] == x && oy[0] == y, "original point first");
      CHECK(n <= (m == MM_MIR_OFF ? 1 : m == MM_MIR_4 ? 4 : 2), "point count");
      for (k = 0; k < n; k++) {
        CHECK(ox[k] < w && oy[k] < h, "mirror stays on the map");
        for (j = 0; j < k; j++) CHECK(ox[j] != ox[k] || oy[j] != oy[k], "no duplicate points");
      }
      if (m == MM_MIR_OFF) CHECK(!mm_mirror_nest(m, x, y, w, h, &nx, &ny), "no nest mirror when off");
      else if (mm_mirror_nest(m, x, y, w, h, &nx, &ny)) {
        CHECK(nx < w && ny < h && (nx != x || ny != y), "mirrored nest elsewhere on the map");
        CHECK(m != MM_MIR_LR || (ny == y && nx == w - 1 - x), "left-right nest");
        CHECK(m != MM_MIR_TB || (nx == x && ny == h - 1 - y), "top-bottom nest");
      }
    }
}

static void test_region(void) {
  uint8_t x, y; uint16_t n, ref = 0;
  memset(hgt, 2, sizeof hgt); memset(food, 0, sizeof food); memset(seen, 0, sizeof seen);
  /* a water ring splits the 40x30 map into inside (10x10) and outside */
  for (y = 5; y < 17; y++) for (x = 5; x < 17; x++) if (x == 5 || y == 5 || x == 16 || y == 16) hgt[y * S + x] = 0;
  n = mm_region(hgt, food, S, 40, 30, 10, 10, queue, seen);
  CHECK(n == 100, "inside of the ring");
  for (y = 0; y < 30; y++) for (x = 0; x < 40; x++) if (seen[y * S + x]) ref++;
  CHECK(ref == 100, "marked cells match the count");
  CHECK(mm_region(hgt, food, S, 40, 30, 12, 12, queue, seen) == 0, "already marked region is not walked again");
  n = mm_region(hgt, food, S, 40, 30, 0, 0, queue, seen);
  CHECK(n == 40 * 30 - 144, "outside of the ring");
  food[0] = 1; memset(seen, 0, sizeof seen);
  CHECK(mm_region(hgt, food, S, 40, 30, 0, 0, queue, seen) == 1, "berries are their own region");
  memset(seen, 0, sizeof seen);
  CHECK(mm_region(hgt, food, S, 96, 96, 95, 95, queue, seen) >= 1, "largest map corner");
  CHECK(mm_region(hgt, food, S, 40, 30, 40, 0, queue, seen) == 0, "off the map");
}

static void test_codec(void) {
  static uint8_t buf[MM_HDR + 96 * 96];
  uint8_t nests[4] = {3, 90, 92, 4}, w, h, n2[4], t;
  State s;
  for (t = 0; t < 2; t++) for (w = 32; w <= 96; w = (uint8_t)(w + 16)) for (h = 32; h <= 96; h = (uint8_t)(h + 16)) {
    uint16_t len; uint8_t rw, rh;
    fill_map(w, h, t);
    grab(&s, w, h, nests);
    len = mm_encode(buf, hgt, food, S, w, h, nests);
    CHECK(len == mm_encoded_len(hgt, food, S, w, h), "length prediction");
    CHECK(len <= MM_HDR + (w * h + 1) / 2, "never larger than two cells per byte");
    memset(hgt, 9, sizeof hgt); memset(food, 9, sizeof food);
    mm_decode(buf, hgt, food, S, &rw, &rh, n2);
    CHECK(same(&s, rw, rh, n2), "snapshot round trip");
  }
}

static void test_history(void) {
  uint8_t w = 48, h = 40, nests[4] = {4, 34, 43, 5}, step, i, k;
  int cur = 0, top = 0;           /* model: states[0..top], current index cur */
  mm_hist_clear(&hist);
  fill_map(w, h, 0); grab(&states[0], w, h, nests);
  CHECK(!mm_can_undo(&hist) && !mm_can_redo(&hist), "fresh history is empty");
  for (step = 0; step < 200; step++) {
    uint32_t r = rnd() % 10;
    if (r < 5 || !cur) {                          /* an edit */
      mm_begin_edit(&hist, hgt, food, S, w, h, nests);
      scribble(w, h, nests);
      if (rnd() % 7 == 0) { w = (uint8_t)(32 + (rnd() % 9) * 8); h = (uint8_t)(32 + (rnd() % 9) * 8);
        for (i = 0; i < h; i++) for (k = 0; k < w; k++) { hgt[i * S + k] = 2; food[i * S + k] = 0; } }
      nests[0] = (uint8_t)(rnd() % w); nests[1] = (uint8_t)(rnd() % h);
      if (top + 1 >= 64) { memmove(&states[0], &states[1], sizeof(State) * 63); top--; cur--; }
      cur++; top = cur; grab(&states[cur], w, h, nests);
    } else if (r < 8) {
      uint8_t ok = mm_undo(&hist, hgt, food, S, &w, &h, nests);
      if (ok) { cur--; CHECK(same(&states[cur], w, h, nests), "undo restores the previous map"); }
      else CHECK(same(&states[cur], w, h, nests), "failed undo leaves the map alone");
    } else {
      uint8_t ok = mm_redo(&hist, hgt, food, S, &w, &h, nests);
      if (ok) { cur++; CHECK(cur <= top && same(&states[cur], w, h, nests), "redo returns the newer map"); }
      else CHECK(same(&states[cur], w, h, nests), "failed redo leaves the map alone");
    }
    CHECK(hist.used <= MM_HIST_BYTES && hist.n <= MM_HIST_MAX && hist.pos <= hist.n, "history bounds");
  }
  /* walk all the way back as far as the pool kept, then forward again */
  k = 0; while (mm_undo(&hist, hgt, food, S, &w, &h, nests)) { cur--; k++; CHECK(cur >= 0 && same(&states[cur], w, h, nests), "deep undo"); }
  CHECK(k >= 5, "several undo steps kept for small maps");
  while (mm_redo(&hist, hgt, food, S, &w, &h, nests)) { cur++; CHECK(same(&states[cur], w, h, nests), "deep redo"); }
}

static void test_noisy_large(void) {
  uint8_t w = 96, h = 96, nests[4] = {4, 90, 91, 5}, i;
  State a, b;
  mm_hist_clear(&hist);
  for (i = 0; i < 6; i++) { fill_map(w, h, 1); mm_begin_edit(&hist, hgt, food, S, w, h, nests); }
  fill_map(w, h, 1); grab(&a, w, h, nests);
  mm_begin_edit(&hist, hgt, food, S, w, h, nests);
  fill_map(w, h, 1); grab(&b, w, h, nests);
  CHECK(mm_undo(&hist, hgt, food, S, &w, &h, nests) && same(&a, w, h, nests), "noisy 96x96: one undo always works");
  CHECK(mm_redo(&hist, hgt, food, S, &w, &h, nests) && same(&b, w, h, nests), "noisy 96x96: redo after undo");
  CHECK(hist.used <= MM_HIST_BYTES, "noisy maps stay inside the pool");
}

int main(void) {
  test_apply(); test_mirror(); test_region(); test_codec(); test_history(); test_noisy_large();
  if (fails) { printf("Map Maker FAIL: %u checks\n", fails); return 1; }
  printf("Map Maker PASS: tools, nest safety, mirror points, fill regions, snapshot codec, undo/redo history and 96x96 noisy maps\n");
  return 0;
}
