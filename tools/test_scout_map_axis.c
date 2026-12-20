#include <assert.h>
#include <stdio.h>
#include "scout_map_axis.h"

int main(void) {
    unsigned width, height, checks = 0, centers = 0, recovered = 0;
    for (width = 1; width <= 96; ++width) {
        for (height = 1; height <= 96; ++height) {
            unsigned side = width > height ? width : height;
            unsigned n, x, col;
            unsigned char samples[96], lookup[96];
            for (n = 0; n < 2; ++n) {
                unsigned cells = n ? height : width;
                unsigned pad = (96 - cells * 96 / side) / 2;
                assert(scout_map_axis(samples, cells, side) == pad);
                for (x = 0; x < 96; ++x) {
                    unsigned legacy;
                    col = x >= pad ? (x - pad) * side / 96 : 255;
                    if (col >= cells) col = 255;
                    legacy = x >= 96 - pad ? 255 : col;
                    assert(samples[x] == col);
                    if (legacy != col) {
                        assert(x == 96 - pad && col == cells - 1);
                        ++recovered;
                    }
                    ++checks;
                }
                scout_map_centers(samples, lookup);
                for (col = 0; col < cells; ++col) {
                    x = scout_map_pixel_center(col, pad, side);
                    assert(x < 96 && samples[x] == col && lookup[col] == x);
                    ++centers;
                }
            }
        }
    }
    printf("Scout-map marker removal: %u marker pixels restore to the original cell\n", centers);
    assert(recovered);
    printf("Scout-map projection: %u coordinate comparisons, %u clipped edge pixels recovered\n",
           checks, recovered);
    return 0;
}
