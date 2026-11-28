"""E3 / E2 / E11 / E6 / E1 numbers from the recordings."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from common import load, holds

OUT = {}

# ---------- E3 load accuracy ----------
E3 = {"20261118_142510": 0.200, "20261118_143158": 0.350, "20261118_144318": 0.550,
      "20261118_144929": 0.750, "20261118_145809": 0.850}
e3 = []
for lid, true in E3.items():
    d = load(lid)
    ok = (d["state"] != "FAULT") & (d["load"] > 0.1)
    hs = holds(d["t"], d["boom"], min_s=4, tol=0.3, settle=2.0, ok=ok)
    t_top = max(hs, key=lambda h: h[2])[0]          # protocol = upward pass only
    for t0, t1, b in [h for h in hs if h[0] <= t_top]:
        m = (d["t"] >= t0 + 2) & (d["t"] <= t1) & ok
        e3.append(dict(true=true, boom=b, load=float(np.mean(d["load"][m])), raw=float(np.mean(d["loadRaw"][m]))))
for r in e3:
    r["err_g"] = (r["load"] - r["true"]) * 1000
    r["err_pct"] = 100 * (r["load"] - r["true"]) / r["true"]
    r["raw_pct"] = 100 * (r["raw"] - r["true"]) / r["true"]
    print(f"E3 {r['true']:.2f} kg  boom {r['boom']:5.1f}  corr {r['err_g']:+6.1f} g ({r['err_pct']:+5.2f}%)  raw {r['raw_pct']:+6.1f}%")
eg = np.array([r["err_g"] for r in e3]); ep = np.array([r["err_pct"] for r in e3])
tr = np.array([r["true"] for r in e3]); ld = np.array([r["load"] for r in e3])
k, c = np.polyfit(tr, ld, 1); r2 = np.corrcoef(tr, ld)[0, 1] ** 2
print(f"E3 n={len(e3)} mean {eg.mean():+.1f} g, worst {np.abs(eg).max():.1f} g, rms {np.sqrt((eg**2).mean()):.1f} g, worst {np.abs(ep).max():.2f}%, "
      f"fit {k:.4f}x+{c*1000:.1f} g R2 {r2:.5f}; raw worst {min(r['raw_pct'] for r in e3):.1f}%")
OUT["e3"] = e3

# ---------- E2 boom angle vs phone ----------
e2 = []
for lid in ("20261118_102221", "20261118_102910"):
    d = load(lid)
    ok = d["state"] != "FAULT"
    for t0, t1, b in holds(d["t"], d["boom"], min_s=8, tol=0.4, settle=2.0, ok=ok):
        ref = round(b / 10) * 10
        if ref >= 10 and abs(b - ref) < 2:
            e2.append(dict(run=lid, ref=ref, imu=b, err=b - ref, t0=t0))
for r in e2:
    print(f"E2 {r['run'][-6:]} ref {r['ref']:2d}  imu {r['imu']:6.2f}  err {r['err']:+.2f}")
er = np.array([r["err"] for r in e2])
print(f"E2 n={len(e2)} mean {er.mean():+.2f} max {er.max():+.2f} min {er.min():+.2f}")
OUT["e2"] = e2

# ---------- E11 boom repeatability ----------
d = load("20261119_164258")
ok = d["state"] != "FAULT"
e11 = [dict(target=(5 if b < 12 else 20), mean=b, dur=t1 - t0) for t0, t1, b in
       holds(d["t"], d["boom"], min_s=12, tol=0.6, settle=2.0, ok=ok) if 3 < b < 25]
for tgt in (5, 20):
    v = np.array([r["mean"] for r in e11 if r["target"] == tgt])
    print(f"E11 {tgt} deg: n={len(v)} mean {v.mean():.2f} sd {v.std(ddof=1):.3f} spread {v.max()-v.min():.2f}")
OUT["e11"] = e11

# ---------- E6 FAULT episodes in the armed E5 takes ----------
E5 = ["20261119_145340", "20261119_144151", "20261119_144453", "20261119_145752", "20261119_150009",
      "20261119_150309", "20261119_151649", "20261119_152103", "20261119_153119", "20261119_153437",
      "20261119_153851", "20261119_155138"]
eps, total = [], 0.0
for lid in E5:
    d = load(lid)
    t, st = d["t"], d["state"]
    total += t[-1] - t[0]
    i = 0
    while i < len(t):
        if st[i] == "FAULT":
            j = i
            while j + 1 < len(t) and st[j + 1] == "FAULT":
                j += 1
            before = st[i - 1] if i > 0 else "OK"
            moving = bool(np.any(d["m2"][max(0, i - 3):i] != 0))
            eps.append(dict(dur=t[j] - t[i] + 0.02, before=before, moving=moving))
            i = j + 1
        else:
            i += 1
du = np.array([e["dur"] for e in eps])
from collections import Counter
print(f"E6 armed {total/60:.1f} min, {len(eps)} FAULT episodes, median {np.median(du):.2f} s, p90 {np.percentile(du,90):.2f}, max {du.max():.1f}, "
      f"FAULT time {du.sum()/total*100:.1f}%, started in {Counter(e['before'] for e in eps)}, while moving {sum(e['moving'] for e in eps)}")
OUT["e6"] = eps

json.dump(OUT, open(os.path.join(os.path.dirname(__file__), "results.json"), "w"), indent=1, default=float)
