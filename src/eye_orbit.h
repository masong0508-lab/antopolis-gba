#ifndef ANT_EYE_ORBIT_H
#define ANT_EYE_ORBIT_H
#include <stdint.h>

enum { EYE_ORBIT_CAMERA = 1, EYE_ORBIT_SWITCH = 2, EYE_CHASE_START = 47 };
typedef struct { uint8_t offset, select_state; } EyeOrbit;
typedef struct { int32_t x, y; } EyePosition;

/* Conflicting levels are neutral on this axis only. Pass raw LEFT/RIGHT
 * to orbit arbitration so an ambiguous Select chord cannot swap workers. */
static inline uint16_t eye_neutral_pair(uint16_t pad, uint16_t pair) {
    return (pad & pair) == pair ? (uint16_t)(pad & ~pair) : pad;
}

/* Select taps still select the next worker. An orbit chord consumes the tap. */
static inline uint8_t eye_orbit_input(EyeOrbit *o, uint8_t chase, uint8_t select,
                                     uint8_t pressed, uint8_t left, uint8_t right,
                                     uint8_t driving) {
    if (!chase) return (select && pressed) ? EYE_ORBIT_SWITCH : 0;
    if (select) {
        if (!o->select_state) o->select_state = 1;
        if (left || right) {
            o->select_state = 2;
            o->offset = (uint8_t)(o->offset + (right ? 3 : 0) - (left ? 3 : 0));
            return EYE_ORBIT_CAMERA;
        }
        if (o->select_state == 2) return EYE_ORBIT_CAMERA;
        /* Drive chords consume the tap without suppressing movement.
         * Keep that decision even if Select is the last key released. */
        if (driving) { o->select_state = 3; o->offset = 0; }
        return 0;
    }
    uint8_t swap = o->select_state == 1;
    o->select_state = 0;
    if (driving || swap) o->offset = 0;
    return swap ? EYE_ORBIT_SWITCH : 0;
}

static inline EyePosition eye_camera_position(int32_t x, int32_t y, int32_t cs,
                                              int32_t sn, uint8_t chase) {
    EyePosition p = {x, y};
    if (chase) { p.x -= cs * 5 / 2; p.y -= sn * 5 / 2; }
    return p;
}

static inline int32_t eye_ground_distance(uint8_t y, uint8_t chase) {
    return chase ? 516096 / (2 * (int32_t)y - 83) : 129024 / (2 * (int32_t)y - 127);
}
static inline int32_t eye_ground_screen_y(int32_t depth, uint8_t chase) {
    return chase ? 42 + 32256 / depth : 64 + 8064 / depth;
}
#endif
