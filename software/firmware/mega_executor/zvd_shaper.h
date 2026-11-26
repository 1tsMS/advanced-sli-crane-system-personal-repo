// ============================================================
//  ZVD input shaper on a speed reference (pure logic, host-tested)
//
//  output(t) = 0.25 * ref(t) + 0.5 * ref(t - T/2) + 0.25 * ref(t - T)
//  Every change of the reference is applied in three steps: a quarter now,
//  half T/2 later, the last quarter T later. For a pendulum of period T the
//  sway is cancelled like ZV (0.5 / 0.5), but the zero is flat: a 20 % error in
//  T leaves ~10 % of the sway (ZV: ~31 %). Price: a move ends T later, not T/2.
//  Light damping (zeta ~0.03 measured) is ignored: it costs well under 1 %.
// ============================================================
#ifndef ZVD_SHAPER_H
#define ZVD_SHAPER_H

#include <stdint.h>

class ZvdShaper {
public:
    static const uint8_t QUEUE = 8;   // pending changes per delay line

    void reset() { _ref = 0.0f; _half.reset(); _full.reset(); }

    void setHalfPeriod(uint32_t ms) { _halfMs = ms; }
    uint32_t halfPeriod() const { return _halfMs; }

    /** Current (unshaped) reference: 0 = operator not commanding anything. */
    float ref() const { return _ref; }

    /** New reference at nowMs: a quarter now, half at T/2, the last quarter at T. */
    void setRef(float ref, uint32_t nowMs) {
        if (ref == _ref) return;          // held buttons repeat the same command
        _ref = ref;
        _half.push(nowMs + _halfMs, ref);
        _full.push(nowMs + 2 * _halfMs, ref);
    }

    /** Shaped speed at nowMs (signed). */
    float update(uint32_t nowMs) {
        _half.apply(nowMs);
        _full.apply(nowMs);
        return 0.25f * _ref + 0.5f * _half.value + 0.25f * _full.value;
    }

private:
    /** The reference as it was a fixed delay ago: a queue of timed changes. */
    struct Delay {
        struct Event { uint32_t atMs; float value; };
        Event   q[QUEUE];
        uint8_t head = 0, count = 0;
        float   value = 0.0f;

        void reset() { head = count = 0; value = 0.0f; }

        void push(uint32_t atMs, float v) {
            if (count == QUEUE) {         // full: apply the oldest pending change now
                value = q[head].value;
                head = (uint8_t)((head + 1) % QUEUE);
                count--;
            }
            Event& e = q[(head + count) % QUEUE];
            e.atMs  = atMs;
            e.value = v;
            count++;
        }

        void apply(uint32_t nowMs) {
            while (count && (int32_t)(nowMs - q[head].atMs) >= 0) {
                value = q[head].value;
                head = (uint8_t)((head + 1) % QUEUE);
                count--;
            }
        }
    };

    Delay    _half, _full;   // reference T/2 ago and T ago
    uint32_t _halfMs = 0;
    float    _ref = 0.0f;    // reference now
};

#endif // ZVD_SHAPER_H
