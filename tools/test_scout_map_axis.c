#include <assert.h>
#include <stdio.h>
#include "scout_map_axis.h"

int main(void) {
    unsigned width, height, checks = 0;
    for (width = 1; width <= 96; ++width) {
        for (height = 1; height <= 96; ++height) {
            unsigned side = width > height ? width : height;
            unsigned n, x, col;
            unsigned char samples[96];
            for (n = 0; n < 2; ++n) {
                unsigned cells = n ? height : width;
                unsigned pad = (96 - cells * 96 / side) / 2;
                assert(scout_map_axis(samples, cells, side) == pad);
                for (x = 0; x < 96; ++x) {
                    col = x >= pad ? (x - pad) * side / 96 : 255;
                    if (x >= 96 - 2 * pad + pad || col >= cells) col = 255;
                    assert(samples[x] == col);
                    ++checks;
                }
            }
        }
    }
    printf("Scout map native projection parity: %u legacy-coordinate comparisons\n", checks);
    return 0;
}
