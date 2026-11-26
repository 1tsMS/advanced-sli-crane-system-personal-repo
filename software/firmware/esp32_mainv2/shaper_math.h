// ============================================================
//  Swing input shaping: pendulum half period for the Mega's ZVD shaper
//
//  Pure math (no Arduino), unit-tested in host_tests/.
//  The hanging load swings like a pendulum of effective length L, so its
//  period is T = 2 pi sqrt(L / g) and the shaper's impulses are T/2 apart.
//  L = hook drop (rope, follows the winch) + load offset below the hook tip.
//  The offset is NOT the CG distance for a bulky load (a box swings as a
//  compound pendulum, L_eff = I / (m d) > d), so it is calibrated: time a free
//  swing, L_meas = g (T / 2 pi)^2, offset = L_meas - hook drop at that moment.
// ============================================================
#ifndef SHAPER_MATH_H
#define SHAPER_MATH_H

#include <math.h>
#include <stdint.h>

#define SHAPER_G_MM_S2  9810.0f
#define SHAPER_PI       3.14159265f   // M_PI is not standard C++

/** Pendulum length used for shaping: the override if given, else hook drop + load CG offset, clamped. */
inline float shaper_lengthMm(float hookDropMm, float overrideMm, float cgMm, float minMm, float maxMm) {
    float L = (overrideMm > 0.0f) ? overrideMm : hookDropMm + cgMm;
    if (!(L == L)) L = minMm;          // NaN (rope never referenced)
    if (L < minMm) L = minMm;
    if (L > maxMm) L = maxMm;
    return L;
}

/** Load offset below the hook tip from a measured length; NaN if the hook drop is unknown. */
inline float shaper_loadOffsetMm(float measuredLenMm, float hookDropMm) {
    return measuredLenMm - hookDropMm;  // NaN propagates
}

/** T/2 in ms for a pendulum of length lengthMm. */
inline uint16_t shaper_halfPeriodMs(float lengthMm) {
    return (uint16_t)(1000.0f * SHAPER_PI * sqrtf(lengthMm / SHAPER_G_MM_S2) + 0.5f);
}

#endif // SHAPER_MATH_H
