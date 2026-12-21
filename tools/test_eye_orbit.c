#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include "../src/eye_orbit.h"
int main(void) {
    for (uint16_t pad = 0; pad < 1024; ++pad) {
        uint16_t got = eye_neutral_pair(pad, 0x30u);
        if (got != ((pad & 0x30u) == 0x30u ? pad ^ 0x30u : pad)) return 1;
    }

    EyeOrbit o = {0,0};
    EyePosition p;
    int32_t d;
    unsigned n;
    assert(!eye_orbit_input(&o, 1, 1, 1, 0, 0, 0));
    assert(o.offset == 0);
    assert(eye_orbit_input(&o, 1, 1, 1, 0, 1, 0) == EYE_ORBIT_CAMERA);
    assert(o.offset == 3);
    assert(!eye_orbit_input(&o, 1, 0, 0, 0, 0, 0));
    assert(o.offset == 3);
    assert(!eye_orbit_input(&o, 1, 0, 0, 0, 0, 1));
    assert(o.offset == 0);
    assert(!eye_orbit_input(&o, 1, 1, 0, 0, 0, 0));
    assert(eye_orbit_input(&o, 1, 0, 0, 0, 0, 0) == EYE_ORBIT_SWITCH);
    assert(!eye_orbit_input(&o, 1, 1, 1, 0, 0, 1));
    assert(!eye_orbit_input(&o, 1, 1, 0, 0, 0, 0));
    assert(!eye_orbit_input(&o, 1, 0, 0, 0, 0, 0));
    assert(eye_orbit_input(&o, 0, 1, 1, 1, 0, 0) == EYE_ORBIT_SWITCH);
    assert(o.offset == 0);
    for(n=0;n<86;n++) (void)eye_orbit_input(&o,1,1,0,1,0,0);
    assert(o.offset == 254);
    p=eye_camera_position(256,512,256,0,1);
    assert(p.x == -384 && p.y == 512);
    p=eye_camera_position(256,512,0,-256,1);
    assert(p.x == 256 && p.y == 1152);
    p=eye_camera_position(256,512,0,-256,0);
    assert(p.x == 256 && p.y == 512);
    d = eye_ground_distance(92, 1);
    assert(d >= 640*8-16 && d <= 640*8+16);
    assert(eye_ground_screen_y(640,1)==92);
    assert(eye_ground_screen_y(640,0)==76);
    assert(eye_ground_distance(47,1) > 40000);
    assert(eye_ground_distance(127,1) < 4000);
    puts("ANT EYE orbit input, projection and fallback: PASS");
    return 0;
}
