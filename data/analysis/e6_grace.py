"""E5 speed trend and E6 FAULT grace, as run on 19 Nov 2026 (run e5.py first: it writes e5_tries.json).

Speed trend: least-squares slope of the peak load % against approach speed, per cut rule.
Grace: a FAULT that starts while the boom motor is moving up (m2 == 1) either stops the boom
(m2 drops to 0 during the FAULT) or rides through on the 3 s grace.
"""
import json
import numpy as np
from common import load
from e5 import LIFTS

T = json.load(open("e5_tries.json"))
for m in "RPS":
    s = np.array([x["speed"] for x in T if x["mode"] == m])
    p = np.array([x["peak"] for x in T if x["mode"] == m])
    k, c = np.polyfit(s, p, 1)
    print(m, "slope %.3f %%/(deg/s)" % k, "r %.2f" % np.corrcoef(s, p)[0, 1],
          "speed range %.1f-%.1f" % (s.min(), s.max()), "mean %.2f sd %.2f" % (p.mean(), p.std(ddof=1)))

stopped = rode = 0
maxafter = []
for lid in LIFTS:
    d = load(lid)
    t, st, m2, pct = d["t"], d["state"], d["m2"], d["pct"]
    i = 0
    while i < len(t):
        if st[i] == "FAULT":
            j = i
            while j + 1 < len(t) and st[j + 1] == "FAULT":
                j += 1
            if i > 0 and m2[i - 1] == 1:
                if np.any(m2[i:j + 1] == 0):
                    stopped += 1
                else:
                    rode += 1
            k = np.searchsorted(t, t[j] + 1.0)
            v = pct[j + 1:k + 1]
            v = v[v < 900]
            if len(v):
                maxafter.append(v.max())
            i = j + 1
        else:
            i += 1
print("E6 boom-up FAULTs: stopped", stopped, "rode through", rode)
ma = np.array(maxafter)
print("max load % within 1 s after a FAULT:", ma.max(), "count > 100:", int((ma > 100).sum()), "of", len(ma))
