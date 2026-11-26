// ============================================================
//  PC unit tests for the swing input shaper
//    mega_executor/zvd_shaper.h  (1/4 now, 1/2 at T/2, 1/4 at T)
//    esp32_mainv2/shaper_math.h  (T/2 from the pendulum length)
//
//  Build + run from software/firmware:
//    g++ -std=c++17 -Wall -Wextra -I mega_executor -I esp32_mainv2 -I host_tests host_tests/test_shaper.cpp -o host_tests/test_shaper && host_tests/test_shaper
// ============================================================
#include "zvd_shaper.h"
#include "shaper_math.h"
#include <cmath>
#include <cstdio>
#include <initializer_list>

#include "check.h"

static void test_half_period() {
    // T/2 = pi sqrt(L/g): 150 mm -> 389 ms, 400 mm -> 634 ms
    CHECK_NEAR(shaper_halfPeriodMs(150.0f), 389, 1);
    CHECK_NEAR(shaper_halfPeriodMs(400.0f), 634, 1);
    // Length: hook drop + CG offset, override wins, clamped, NaN safe
    CHECK_NEAR(shaper_lengthMm(150.0f, 0.0f, 25.0f, 50.0f, 1500.0f), 175.0f, 1e-4);
    CHECK_NEAR(shaper_lengthMm(150.0f, 300.0f, 25.0f, 50.0f, 1500.0f), 300.0f, 1e-4);
    CHECK_NEAR(shaper_lengthMm(-80.0f, 0.0f, 25.0f, 50.0f, 1500.0f), 50.0f, 1e-4);
    CHECK_NEAR(shaper_lengthMm(9000.0f, 0.0f, 25.0f, 50.0f, 1500.0f), 1500.0f, 1e-4);
    CHECK_NEAR(shaper_lengthMm(NAN, 0.0f, 25.0f, 50.0f, 1500.0f), 50.0f, 1e-4);
    // Measured L (timed swing, 20 Nov box: T = 1.00 s -> 248 mm) at hook drop 120
    // becomes a 128 mm offset, so after winching to 150 mm L = 278 mm
    const float off = shaper_loadOffsetMm(248.0f, 120.0f);
    CHECK_NEAR(off, 128.0f, 1e-4);
    CHECK_NEAR(shaper_lengthMm(150.0f, 0.0f, off, 50.0f, 1500.0f), 278.0f, 1e-4);
    CHECK(std::isnan(shaper_loadOffsetMm(248.0f, NAN)));   // rope unknown: caller keeps L fixed
    CHECK_NEAR(shaper_halfPeriodMs(248.5f), 500, 1);         // T = 1.00 s
}

static void test_start_and_release() {
    ZvdShaper s; s.reset(); s.setHalfPeriod(400);
    s.setRef(1000.0f, 0);
    CHECK_NEAR(s.update(0),   250.0f, 1e-3);    // a quarter at once
    CHECK_NEAR(s.update(399), 250.0f, 1e-3);
    CHECK_NEAR(s.update(400), 750.0f, 1e-3);    // + half at T/2
    CHECK_NEAR(s.update(799), 750.0f, 1e-3);
    CHECK_NEAR(s.update(800), 1000.0f, 1e-3);   // full speed at T
    // held button repeats: no new event
    s.setRef(1000.0f, 900); s.setRef(1000.0f, 950);
    CHECK_NEAR(s.update(990), 1000.0f, 1e-3);
    // release: 3/4, 1/4, stop at T
    s.setRef(0.0f, 1000);
    CHECK_NEAR(s.update(1000), 750.0f, 1e-3);
    CHECK_NEAR(s.update(1400), 250.0f, 1e-3);
    CHECK_NEAR(s.update(1799), 250.0f, 1e-3);
    CHECK_NEAR(s.update(1800), 0.0f, 1e-3);
    CHECK(s.ref() == 0.0f);
}

static void test_reversal() {
    ZvdShaper s; s.reset(); s.setHalfPeriod(300);
    s.setRef(800.0f, 0);  s.update(700);
    s.setRef(-800.0f, 1000);
    CHECK_NEAR(s.update(1000), 400.0f, 1e-3);   // slows to half
    CHECK_NEAR(s.update(1300), -400.0f, 1e-3);  // half speed the new way at T/2
    CHECK_NEAR(s.update(1600), -800.0f, 1e-3);  // full speed at T
}

static void test_reset_and_overflow() {
    ZvdShaper s; s.reset(); s.setHalfPeriod(500);
    s.setRef(600.0f, 0);
    s.reset();                                   // hard stop drops the pending half
    CHECK_NEAR(s.update(600), 0.0f, 1e-3);
    // more changes than the queue holds inside T/2: oldest applied early, never stuck
    for (int i = 1; i <= 12; i++) s.setRef(100.0f * i, (uint32_t)i);
    CHECK_NEAR(s.update(5000), 1200.0f, 1e-3);   // settles on the last reference
    s.setRef(0.0f, 6000);
    CHECK_NEAR(s.update(7000), 0.0f, 1e-3);
}

/**
 * Pendulum hanging from a point moving along a line at speed v(t):
 *   theta'' = -(g/L) sin(theta) - a(t)/L * cos(theta)
 * Residual sway after a move must be near zero with ZVD, large without.
 */
static double residualSwayDeg(bool shaped, float lengthMm, float shaperLengthMm = 0.0f) {
    const double g = 9810.0, L = lengthMm;
    const uint32_t half = shaper_halfPeriodMs(shaperLengthMm > 0.0f ? shaperLengthMm : lengthMm);
    ZvdShaper s; s.reset(); s.setHalfPeriod(half);
    const double vmax = 60.0;             // mm/s of the suspension point
    double th = 0, om = 0, vPrev = 0, maxAfter = 0;
    const double dt = 0.0005;
    for (int k = 0; k < (int)(6.0 / dt); k++) {
        const double t = k * dt;
        const uint32_t ms = (uint32_t)(t * 1000.0 + 0.5);
        const double refV = (t < 1.5) ? vmax : 0.0;          // operator holds 1.5 s
        double v;
        if (shaped) { s.setRef((float)refV, ms); v = s.update(ms); }
        else        { v = refV; }
        const double a = (v - vPrev) / dt; vPrev = v;
        const double alpha = -(g / L) * std::sin(th) - (a / L) * std::cos(th);
        om += alpha * dt; th += om * dt;
        if (t > 1.5 + 2.0 * half / 1000.0 + 0.05) maxAfter = std::fmax(maxAfter, std::fabs(th));
    }
    return maxAfter * 180.0 / SHAPER_PI;
}

static void test_pendulum_sim() {
    for (float L : {150.0f, 250.0f, 400.0f}) {
        const double raw = residualSwayDeg(false, L), zvd = residualSwayDeg(true, L);
        std::printf("  L=%3.0f mm  residual sway unshaped %.3f deg, ZVD %.4f deg\n", L, raw, zvd);
        CHECK(raw > 0.5);
        CHECK(zvd < 0.05 * raw);
    }
    // Robustness: period 20 % off either way (L ratio 1.44 / 0.69). ZV would
    // leave ~31 %, ZVD ~10 %
    const double raw = residualSwayDeg(false, 250.0f);
    for (float Ls : {360.0f, 174.0f}) {
        const double off = residualSwayDeg(true, 250.0f, Ls);
        std::printf("  L=250 mm, shaper tuned for %3.0f mm: ZVD %.3f deg (%.0f %% of unshaped)\n", Ls, off, 100.0 * off / raw);
        CHECK(off < 0.15 * raw);
    }
    // 20 Nov box: real L 248 mm, old default L = hook drop 120 + 25 = 145 mm
    const double rawBox = residualSwayDeg(false, 248.0f);
    const double oldDef = residualSwayDeg(true, 248.0f, 145.0f);
    std::printf("  box L=248 mm, shaper on the old default 145 mm: ZVD %.0f %% of unshaped\n", 100.0 * oldDef / rawBox);
    CHECK(oldDef < 0.2 * rawBox);
}

int main() {
    test_half_period();
    test_start_and_release();
    test_reversal();
    test_reset_and_overflow();
    test_pendulum_sim();
    return check_summary("shaper");
}
