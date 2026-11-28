"""E11 telescope repeatability: eight returns to a 40 mm tape mark (lift_20261120_122125).

A hold is a still period of the extension encoder (at least 2 s within 0.15 mm, first 0.5 s dropped).
The holds near 40 mm are the eight returns to the mark; the others are the retracted stop.
"""
import numpy as np
from common import load, holds

d = load("20261120_122125")
t, e = d["t"], d["ext"]
vals = [float(np.nanmedian(e[(t >= a) & (t <= b)])) for a, b, _ in holds(t, e, min_s=2.0, tol=0.15, settle=0.5)]
mark = [v for v in vals if 35 < v < 45]
print("holds at the mark (mm):", [round(v, 2) for v in mark])
print(f"n = {len(mark)}, mean {np.mean(mark):.2f} mm, SD {np.std(mark, ddof=1):.2f} mm, "
      f"spread {max(mark) - min(mark):.2f} mm")
