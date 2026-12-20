#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include "scout_map_axis.h"
#include "scout_map_pack.h"

static unsigned lookups;
static uint8_t sample(uint8_t x, uint8_t y)
{
    return (uint8_t)((x * 13u ^ y * 7u ^ (x ^ y) / 4u) & 15);
}
static uint8_t classified(uint8_t x, uint8_t y) { ++lookups; return sample(x,y); }

int main(void)
{
    unsigned width,height,checks=0,old_total=0,new_total=0;
    for(width=32;width<=96;width+=8)for(height=32;height<=96;height+=8){
        unsigned side=width>height?width:height;
        unsigned px,py,old_size=0;
        uint8_t xs[96],ys[96],last=254;
        uint32_t packed[12];
        scout_map_axis(xs,width,side);
        scout_map_axis(ys,height,side);
        lookups=0;
        for(py=0;py<96;py++){
            if(ys[py]!=last){scout_map_pack(packed,xs,ys[py],classified);last=ys[py];}
            for(px=0;px<96;px++){
                unsigned color=0;
                if(xs[px]!=255&&ys[py]!=255){color=sample(xs[px],ys[py]);old_size++;}
                assert(((packed[px>>3]>>(4*(px&7)))&15)==color);
                checks++;
            }
        }
        assert(lookups == width*height && lookups <= old_size);
        if(width==32 && height==32){
            assert(old_size==9216&&lookups==1024);
            printf("32x32 preview cells classified: %u -> %u\n",old_size,lookups);
        }
        old_total+=old_size;new_total+=lookups;
    }
    printf("Preview parity: %u exact pixels across 81 dimensions, terrain lookups %u -> %u\n",
           checks,old_total,new_total);
    return 0;
}
