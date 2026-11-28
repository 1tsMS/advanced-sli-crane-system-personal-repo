"""E4: state vs load % rule (90/100, 2 % hysteresis). R4: logged capacity vs bilinear chart lookup."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from common import load
from e5 import LIFTS

ANG = np.array([-2, 0, 10, 20, 30, 40, 50.0])
EXT = np.array([0, 20, 45.0])
CAP = np.array([[1.2, 1, .6], [1.2, 1, .6], [1.12, .9, .58], [1.04, .85, .55], [.96, .8, .52], [.88, .75, .5], [.8, .7, .48]])


def bilinear(a, e):
    a = np.clip(a, ANG[0], ANG[-1]); e = np.clip(e, EXT[0], EXT[-1])
    i = min(np.searchsorted(ANG, a, side="right") - 1, len(ANG) - 2)
    j = min(np.searchsorted(EXT, e, side="right") - 1, len(EXT) - 2)
    u = (a - ANG[i]) / (ANG[i + 1] - ANG[i]); v = (e - EXT[j]) / (EXT[j + 1] - EXT[j])
    return (1 - u) * (1 - v) * CAP[i, j] + u * (1 - v) * CAP[i + 1, j] + (1 - u) * v * CAP[i, j + 1] + u * v * CAP[i + 1, j + 1]


n_state = bad_state = 0
n_cap = 0; cap_err = []
counts = {"OK": 0, "WARN": 0, "CUT": 0}
for lid in LIFTS:
    d = load(lid)
    st, pct, cap, boom, ext = d["state"], d["pct"], d["capKg"], d["boom"], d["ext"]
    prev = "OK"
    for k in range(len(st)):
        s = st[k]
        if s == "FAULT" or pct[k] >= 900 or np.isnan(pct[k]):
            continue
        p = pct[k]
        if p >= 100 or (prev == "CUT" and p >= 98):
            exp = "CUT"
        elif p >= 90 or (prev in ("WARN", "CUT") and p >= 88):
            exp = "WARN"
        else:
            exp = "OK"
        n_state += 1
        counts[s] = counts.get(s, 0) + 1
        # pct is logged rounded to 0.1 %: allow 0.1 % at the boundaries
        if s != exp:
            near = min(abs(p - x) for x in (100, 98, 90, 88)) <= 0.1
            if not near:
                bad_state += 1
        prev = s
        if -2 <= boom[k] <= 50 and 0 <= ext[k] <= 45 and not np.isnan(cap[k]):
            n_cap += 1
            cap_err.append(cap[k] - bilinear(boom[k], ext[k]))
ce = np.abs(np.array(cap_err))
print(f"E4: {n_state} samples, states {counts}, mismatches (beyond 0.1 % rounding) {bad_state}")
print(f"R4: {n_cap} samples, |logged cap - bilinear| median {np.median(ce)*1000:.2f} g, p99 {np.percentile(ce,99)*1000:.1f} g, max {ce.max()*1000:.1f} g")
