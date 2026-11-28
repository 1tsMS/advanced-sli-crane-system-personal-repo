"""E5 selectivity: in every CUT sample inside the chart, were boom down (bit 4) or rope pay-out (bit 128) ever blocked?

Inside the chart = load percentage below 900 (outside the chart the firmware logs 999).
"""
import glob, os
import numpy as np
from common import load

HERE = os.path.dirname(os.path.abspath(__file__))
ids = [os.path.basename(p)[5:-4] for p in sorted(glob.glob(os.path.join(HERE, "..", "E5_cut_rules", "lift_*.csv")))]
inside = outside = bad = 0
for i in ids:
    d = load(i)
    cut = d["state"] == "CUT"
    m = cut & (d["pct"] < 900)
    b = np.nan_to_num(d["blocked"]).astype(int)[m]
    inside += int(m.sum())
    outside += int((cut & ~(d["pct"] < 900)).sum())
    bad += int(((b & 4) | (b & 128)).astype(bool).sum())
print(f"{len(ids)} lifts: {inside} CUT samples inside the chart, {bad} with boom down or pay-out blocked "
      f"({outside} CUT samples outside the chart not counted)")
