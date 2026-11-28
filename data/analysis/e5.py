"""E5: boom-up approaches that the SLI stopped; peak load % per approach.
An approach = from the last boom-down motion (or the previous SLI stop) to an SLI stop of boom up,
counted only if it started below 90 % and the boom rose > 3 deg."""
import sys, json, os
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from common import load, name

LIFTS = ["20261119_145340", "20261119_144151", "20261119_144453", "20261119_145752",
         "20261119_150009", "20261119_150309", "20261119_151649", "20261119_152103", "20261119_153119",
         "20261119_153437", "20261119_153851", "20261119_155138"]
UP_BIT = 8  # boom (axis 2) direction up -> bit (2-1)*2+1 = 3


def stops(d):
    """Indices j where a boom-up run ends because the SLI (not FAULT) blocked boom up."""
    t, m2, blk, st = d["t"], d["m2"], d["blocked"], d["state"]
    out, n = [], len(t)
    for j in range(n - 1):
        if m2[j] == 1 and m2[j + 1] != 1:
            k = np.searchsorted(t, t[j] + 0.3)
            if any((int(b) & UP_BIT) and s != "FAULT" for b, s in zip(blk[j:k + 1], st[j:k + 1]) if not np.isnan(b)):
                out.append(j)
    return out


def approaches(d):
    t, m2, pct, boom, st, ext = d["t"], d["m2"], d["pct"], d["boom"], d["state"], d["ext"]
    valid = (st != "FAULT") & (pct < 900) & ~np.isnan(pct)
    out, prev = [], 0
    for j in stops(d):
        downs = np.where(m2[prev:j] == -1)[0]
        s = prev + (downs[-1] + 1 if len(downs) else 0)
        seg = np.arange(s, j + 1)
        v = seg[valid[seg]]
        prev = j
        if len(v) < 10 or np.min(pct[v]) >= 90 or np.nanmax(boom[v]) - np.nanmin(boom[v]) < 3:
            continue
        w = (t >= t[s]) & (t <= t[j] + 1.0) & valid
        up = (t >= t[j] - 1.5) & (t <= t[j]) & valid & (m2 == 1) & ~np.isnan(boom)
        speed = np.polyfit(t[up], boom[up], 1)[0] if up.sum() > 5 else np.nan
        out.append(dict(t0=float(t[s]), t1=float(t[j]), peak=float(np.max(pct[w])), speed=float(speed),
                        ext=float(np.nanmedian(ext[seg])), i0=int(s), i1=int(j)))
    return out


if __name__ == "__main__":
    res = []
    for lid in LIFTS:
        d = load(lid)
        modes = [m for m in d["cutMode"] if m in ("R", "P", "S")]
        mode = max(set(modes), key=modes.count) if modes else "?"
        for a in approaches(d):
            a.update(lift=lid, name=name(lid), mode=mode)
            res.append(a)
    for r in res:
        print(f"{r['name']:14s} {r['mode']} t={r['t0']:6.1f}-{r['t1']:6.1f} peak={r['peak']:6.1f} v={r['speed']:5.2f} ext={r['ext']:5.1f}")
    json.dump(res, open(os.path.join(os.path.dirname(__file__), "e5_tries.json"), "w"), indent=1)
    print("\nSummary:")
    for setup, em in (("retracted", lambda e: e < 8), ("extended", lambda e: e >= 8)):
        for sp, sm in (("medium <3", lambda v: v < 3.0), ("fast >=3", lambda v: v >= 3.0)):
            row = []
            for m in "RPS":
                p = [r["peak"] for r in res if r["mode"] == m and em(r["ext"]) and sm(r["speed"])]
                row.append(f"{m}: {np.mean(p):6.2f} n={len(p)} [{min(p):.1f}-{max(p):.1f}]" if p else f"{m}: -")
            print(f"{setup:9s} {sp:9s}", " | ".join(row))
    for m in "RPS":
        p = [r["peak"] for r in res if r["mode"] == m]
        print(m, "all", round(np.mean(p), 2), "n", len(p), "max", max(p), ">100:", sum(x > 100.0 for x in p))
