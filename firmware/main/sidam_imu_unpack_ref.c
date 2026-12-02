#include "sidam_imu_unpack.h"
uint32_t sidam_imu_unpack_ref(const uint8_t burst[14], int16_t out[6])
{
    uint32_t sum = 0;
    for (int axis = 0, k = 0; axis < 7; ++axis) {
        if (axis == 3) continue; // temperatura
        int16_t v = (int16_t)(uint16_t)(((uint16_t)burst[axis * 2] << 8) | burst[axis * 2 + 1]);
        out[k++] = v;
        if (axis < 3) sum += (uint32_t)((int32_t)v * v);
    }
    return sum;
}
