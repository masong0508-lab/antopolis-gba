#ifndef MAP_MAKER_H
#define MAP_MAKER_H
/* Map Maker tools that do not touch the GBA hardware, so the same code is
   compiled into the cartridge and into the native test (tools/test_map_maker.c).

   A cell is described by a 3-bit code: bits 0-1 = height (0 water, 1 sand,
   2 grass, 3 hill), bit 2 = berry.  The world arrays use a row stride that
   can be wider than the map (the cartridge uses 128).

   UNDO / REDO history: whole-map snapshots in one fixed byte pool.  Each
   snapshot is an 8-byte header (length, width, height, both nests) followed
   by the cells, run-length coded (one byte = code << 5 | run - 1).  A noisy
   map whose runs would not save space is packed two cells per byte instead
   (width byte bit 7 set), so two snapshots of the largest 96 x 96 map always
   fit.  When the pool or the entry limit is full the oldest step is dropped. */
#include <stdint.h>

/* The pool shares EWRAM with the Empire battle's ants (12 000 bytes, see main.c),
   so it is sized to use all of that block: about a quarter more UNDO steps
   than the first 9 600-byte pool, at no extra RAM. */
#define MM_HIST_BYTES 11992u
#define MM_HIST_MAX 64u
#define MM_HDR 8u
#define MM_PACKED 0x80u

/* edit operations (also the first seven Map Maker tools) */
#define MM_WATER 0u
#define MM_SAND 1u
#define MM_GRASS 2u
#define MM_HILL 3u
#define MM_BERRY 4u
#define MM_RAISE 5u
#define MM_LOWER 6u

/* mirror painting */
#define MM_MIR_OFF 0u
#define MM_MIR_LR 1u      /* left <-> right */
#define MM_MIR_TB 2u      /* top <-> bottom */
#define MM_MIR_4 3u       /* all four quarters */
#define MM_MIR_SPIN 4u    /* half turn around the middle */
#define MM_MIR_N 5u

typedef struct {
  uint8_t pool[MM_HIST_BYTES];
  uint16_t used;        /* bytes of pool in use */
  uint8_t n, pos;       /* snapshots stored; pos: the snapshot equal to the
                           current map when pos < n, else the map is newer */
} MMHist;

static uint8_t mm_code(const uint8_t *hgt, const uint8_t *food, uint16_t i) {
  return (uint8_t)((hgt[i] & 3u) | (food[i] ? 4u : 0u));
}

static uint8_t mm_is_nest(const uint8_t *nests, uint8_t x, uint8_t y) {
  return (uint8_t)((x == nests[0] && y == nests[1]) || (x == nests[2] && y == nests[3]));
}

/* One tool on one cell. Returns 1 when the cell changed.
   Nest cells never become water and never hold a berry. */
static uint8_t mm_apply(uint8_t *hgt, uint8_t *food, uint8_t stride,
                        uint8_t x, uint8_t y, uint8_t op, const uint8_t *nests) {
  uint16_t i = (uint16_t)(y * stride + x);
  uint8_t h = hgt[i], f = food[i], nest = mm_is_nest(nests, x, y);
  if (op <= MM_HILL) {
    if (nest && op == MM_WATER) return 0;
    hgt[i] = op; food[i] = 0;
  } else if (op == MM_BERRY) {
    if (!hgt[i]) hgt[i] = 2;
    if (!nest) food[i] = 1;
  } else if (op == MM_RAISE) {
    if (h < 3) hgt[i] = (uint8_t)(h + 1);
  } else if (op == MM_LOWER) {
    if (h && !(nest && h == 1)) { hgt[i] = (uint8_t)(h - 1); if (h == 1) food[i] = 0; }
  }
  return (uint8_t)(hgt[i] != h || food[i] != f);
}

/* All cells that mirror painting touches for (x, y), the original first.
   Duplicates (cells on a middle line) are left out. Returns the count (1..4). */
static uint8_t mm_mirror_points(uint8_t mode, uint8_t x, uint8_t y, uint8_t w, uint8_t h,
                                uint8_t *ox, uint8_t *oy) {
  uint8_t n = 0, k, j, mx = (uint8_t)(w - 1 - x), my = (uint8_t)(h - 1 - y);
  uint8_t cx[4], cy[4], c = 1;
  cx[0] = x; cy[0] = y;
  if (mode == MM_MIR_LR) { cx[1] = mx; cy[1] = y; c = 2; }
  else if (mode == MM_MIR_TB) { cx[1] = x; cy[1] = my; c = 2; }
  else if (mode == MM_MIR_SPIN) { cx[1] = mx; cy[1] = my; c = 2; }
  else if (mode == MM_MIR_4) { cx[1] = mx; cy[1] = y; cx[2] = x; cy[2] = my; cx[3] = mx; cy[3] = my; c = 4; }
  for (k = 0; k < c; k++) {
    for (j = 0; j < n; j++) if (ox[j] == cx[k] && oy[j] == cy[k]) break;
    if (j == n) { ox[n] = cx[k]; oy[n] = cy[k]; n++; }
  }
  return n;
}

/* Where the red nest goes when YOUR NEST is placed with mirror painting on.
   Returns 0 when mirroring is off or the spot is the nest itself. */
static uint8_t mm_mirror_nest(uint8_t mode, uint8_t x, uint8_t y, uint8_t w, uint8_t h,
                              uint8_t *ox, uint8_t *oy) {
  uint8_t mx = (uint8_t)(w - 1 - x), my = (uint8_t)(h - 1 - y);
  if (mode == MM_MIR_OFF || mode >= MM_MIR_N) return 0;
  if (mode == MM_MIR_LR) { *ox = mx; *oy = y; }
  else if (mode == MM_MIR_TB) { *ox = x; *oy = my; }
  else { *ox = mx; *oy = my; }
  return (uint8_t)(*ox != x || *oy != y);
}

/* Mark (seen = 1) the 4-connected region around (sx, sy) whose cells have
   the same code as (sx, sy). queue must hold w*h entries. Returns cells marked.
   Cells already marked are not walked again, so several seeds can share one
   seen array (mirror painting) and a cell is never counted twice. */
static uint16_t mm_region(const uint8_t *hgt, const uint8_t *food, uint8_t stride,
                          uint8_t w, uint8_t h, uint8_t sx, uint8_t sy,
                          uint16_t *queue, uint8_t *seen) {
  uint16_t head = 0, tail = 0, marked = 0, c;
  uint8_t want, x, y, k;
  static const int8_t DX4[4] = {1, -1, 0, 0}, DY4[4] = {0, 0, 1, -1};
  if (sx >= w || sy >= h || seen[sy * stride + sx]) return 0;
  want = mm_code(hgt, food, (uint16_t)(sy * stride + sx));
  seen[sy * stride + sx] = 1; queue[tail++] = (uint16_t)((sy << 7) | sx); marked++;
  while (head < tail) {
    c = queue[head++]; x = (uint8_t)(c & 127); y = (uint8_t)(c >> 7);
    for (k = 0; k < 4; k++) {
      int16_t ax = (int16_t)(x + DX4[k]), ay = (int16_t)(y + DY4[k]);
      uint16_t i;
      if (ax < 0 || ay < 0 || ax >= w || ay >= h) continue;
      i = (uint16_t)(ay * stride + ax);
      if (seen[i] || mm_code(hgt, food, i) != want) continue;
      seen[i] = 1; queue[tail++] = (uint16_t)((ay << 7) | ax); marked++;
    }
  }
  return marked;
}

/* ---------- undo / redo history ---------- */
static uint16_t mm_rd16(const uint8_t *p) { return (uint16_t)(p[0] | (p[1] << 8)); }

static uint16_t mm_off(const MMHist *hs, uint8_t idx) {
  uint16_t o = 0; uint8_t i;
  for (i = 0; i < idx && i < hs->n; i++) o = (uint16_t)(o + mm_rd16(hs->pool + o));
  return o;
}

static uint16_t mm_rle_len(const uint8_t *hgt, const uint8_t *food, uint8_t stride, uint8_t w, uint8_t h) {
  uint16_t len = 0; uint8_t x, y, run = 0, cur = 255, v;
  for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
    v = mm_code(hgt, food, (uint16_t)(y * stride + x));
    if (v == cur && run < 32) run++;
    else { if (run) len++; cur = v; run = 1; }
  }
  if (run) len++;
  return len;
}

/* Write a snapshot at out (room for MM_HDR + w*h bytes at most). Returns its length. */
static uint16_t mm_encode(uint8_t *out, const uint8_t *hgt, const uint8_t *food, uint8_t stride,
                          uint8_t w, uint8_t h, const uint8_t *nests) {
  uint16_t rle = mm_rle_len(hgt, food, stride, w, h), packed = (uint16_t)((w * h + 1) / 2), len, o = MM_HDR;
  uint8_t x, y, k, run = 0, cur = 255, v, use_pack = (uint8_t)(rle > packed), half = 0;
  len = (uint16_t)(MM_HDR + (use_pack ? packed : rle));
  out[0] = (uint8_t)len; out[1] = (uint8_t)(len >> 8); out[2] = (uint8_t)(w | (use_pack ? MM_PACKED : 0)); out[3] = h;
  for (k = 0; k < 4; k++) out[4 + k] = nests[k];
  for (y = 0; y < h; y++) for (x = 0; x < w; x++) {
    v = mm_code(hgt, food, (uint16_t)(y * stride + x));
    if (use_pack) {
      if (!half) out[o] = v; else out[o++] |= (uint8_t)(v << 4);
      half ^= 1;
    } else if (v == cur && run < 32) run++;
    else { if (run) out[o++] = (uint8_t)((cur << 5) | (run - 1)); cur = v; run = 1; }
  }
  if (!use_pack && run) out[o++] = (uint8_t)((cur << 5) | (run - 1));
  return len;
}

/* The worst case of mm_encode (used to decide whether a snapshot can fit). */
static uint16_t mm_encoded_len(const uint8_t *hgt, const uint8_t *food, uint8_t stride, uint8_t w, uint8_t h) {
  uint16_t rle = mm_rle_len(hgt, food, stride, w, h), packed = (uint16_t)((w * h + 1) / 2);
  return (uint16_t)(MM_HDR + (rle > packed ? packed : rle));
}

static void mm_decode(const uint8_t *in, uint8_t *hgt, uint8_t *food, uint8_t stride,
                      uint8_t *w, uint8_t *h, uint8_t *nests) {
  uint8_t ww = (uint8_t)(in[2] & 0x7F), hh = in[3], pack = (uint8_t)(in[2] & MM_PACKED), x = 0, y = 0, v, run, k;
  uint16_t o = MM_HDR, cell, total = (uint16_t)(ww * hh);
  *w = ww; *h = hh;
  for (k = 0; k < 4; k++) nests[k] = in[4 + k];
  for (cell = 0; cell < total;) {
    if (pack) { v = (uint8_t)((cell & 1) ? in[o++] >> 4 : in[o] & 15); run = 1; }
    else { v = (uint8_t)(in[o] >> 5); run = (uint8_t)((in[o] & 31) + 1); o++; }
    while (run-- && cell < total) {
      hgt[y * stride + x] = (uint8_t)(v & 3); food[y * stride + x] = (uint8_t)((v >> 2) & 1);
      cell++; if (++x == ww) { x = 0; y++; }
    }
  }
}

static void mm_hist_clear(MMHist *hs) { hs->used = 0; hs->n = 0; hs->pos = 0; }

static void mm_drop_oldest(MMHist *hs) {
  uint16_t l, i;
  if (!hs->n) return;
  l = mm_rd16(hs->pool);
  for (i = l; i < hs->used; i++) hs->pool[i - l] = hs->pool[i];
  hs->used = (uint16_t)(hs->used - l); hs->n--; if (hs->pos) hs->pos--;
}

/* Append the current map. Returns how many old snapshots were dropped to make room. */
static uint8_t mm_push(MMHist *hs, const uint8_t *hgt, const uint8_t *food, uint8_t stride,
                       uint8_t w, uint8_t h, const uint8_t *nests) {
  uint16_t need = mm_encoded_len(hgt, food, stride, w, h); uint8_t dropped = 0;
  while (hs->n && (hs->used + need > MM_HIST_BYTES || hs->n >= MM_HIST_MAX)) { mm_drop_oldest(hs); dropped++; }
  if (hs->used + need > MM_HIST_BYTES) return dropped;   /* cannot happen for maps up to 96 x 96 */
  hs->used = (uint16_t)(hs->used + mm_encode(hs->pool + hs->used, hgt, food, stride, w, h, nests));
  hs->n++;
  return dropped;
}

/* Call just before the map changes (a paint stroke, a fill, a resize ...). */
static void mm_begin_edit(MMHist *hs, const uint8_t *hgt, const uint8_t *food, uint8_t stride,
                          uint8_t w, uint8_t h, const uint8_t *nests) {
  hs->used = mm_off(hs, hs->pos); hs->n = hs->pos;          /* forget the redo steps */
  mm_push(hs, hgt, food, stride, w, h, nests);
  hs->pos = hs->n;
}

static uint8_t mm_can_undo(const MMHist *hs) { return (uint8_t)(hs->pos > 0); }
static uint8_t mm_can_redo(const MMHist *hs) { return (uint8_t)(hs->pos + 1 < hs->n); }

static uint8_t mm_undo(MMHist *hs, uint8_t *hgt, uint8_t *food, uint8_t stride,
                       uint8_t *w, uint8_t *h, uint8_t *nests) {
  int16_t target;
  if (!hs->pos) return 0;
  target = (int16_t)(hs->pos - 1);
  if (hs->pos == hs->n) {                                     /* keep the newest map for REDO */
    uint8_t dropped = mm_push(hs, hgt, food, stride, *w, *h, nests);
    target = (int16_t)(target - dropped);
    if (target < 0) { hs->pos = (uint8_t)(hs->n ? hs->n - 1 : 0); return 0; }
  }
  hs->pos = (uint8_t)target;
  mm_decode(hs->pool + mm_off(hs, hs->pos), hgt, food, stride, w, h, nests);
  return 1;
}

static uint8_t mm_redo(MMHist *hs, uint8_t *hgt, uint8_t *food, uint8_t stride,
                       uint8_t *w, uint8_t *h, uint8_t *nests) {
  if (!mm_can_redo(hs)) return 0;
  hs->pos++;
  mm_decode(hs->pool + mm_off(hs, hs->pos), hgt, food, stride, w, h, nests);
  return 1;
}
#endif
