import csv, json, os
import numpy as np

DATA = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def _find(lift_id, ext):
    """Path of data/<experiment>/lift_<id>.<ext>."""
    for sub in sorted(os.listdir(DATA)):
        p = os.path.join(DATA, sub, f"lift_{lift_id}.{ext}")
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"lift_{lift_id}.{ext} not found under {DATA}")
NUM = ["t", "load", "pct", "capKg", "blocked", "boom", "ext", "swing", "m1", "m2", "m3", "m4",
       "imuRejected", "drvIdle", "loadRaw", "imuRaw", "imuSpikes"]


def load(lift_id):
    """Return dict of numpy arrays for a lift id like '20261119_150309'."""
    path = _find(lift_id, "csv")
    rows = list(csv.DictReader(open(path)))
    out = {}
    for k in NUM:
        vals = []
        for r in rows:
            v = r.get(k, "")
            try:
                vals.append(float(v))
            except (TypeError, ValueError):
                vals.append(np.nan)
        out[k] = np.array(vals)
    out["state"] = np.array([r["state"] for r in rows])
    out["cutMode"] = np.array([r.get("cutMode", "") for r in rows])
    return out


def name(lift_id):
    return json.load(open(_find(lift_id, "json"))).get("name", "")


def holds(t, x, min_s=3.0, tol=0.15, settle=1.0, ok=None):
    """Steady segments of x (|x - running seg mean| < tol) longer than min_s.
    Returns list of (t0, t1, mean) using samples after `settle` s."""
    segs, i, n = [], 0, len(x)
    while i < n:
        if np.isnan(x[i]) or (ok is not None and not ok[i]):
            i += 1
            continue
        j = i
        ref = x[i]
        while j + 1 < n and (np.isnan(x[j + 1]) or abs(x[j + 1] - ref) < tol or (ok is not None and not ok[j + 1])):
            j += 1
            if not np.isnan(x[j]) and (ok is None or ok[j]):
                ref = 0.98 * ref + 0.02 * x[j]
        if t[j] - t[i] >= min_s:
            m = (t >= t[i] + settle) & (t <= t[j]) & ~np.isnan(x)
            if ok is not None:
                m &= ok
            if m.sum() > 10:
                segs.append((t[i], t[j], float(np.nanmean(x[m]))))
        i = j + 1
    return segs
