import numpy as np, sys
from scipy.signal import butter, filtfilt
for name in ['IMG_8433', 'IMG_8434']:
    a = np.loadtxt(f'ab/{name}.csv', delimiter=',')
    t, tx, ty, ts, hx, hy, hs = a.T
    fps = 1 / np.median(np.diff(t))
    good = (ts > 0.6) & (hs > 0.5)
    # contiguous centred runs, at least 3 s
    runs = []; i = 0; n = len(t)
    while i < n:
        if good[i]:
            j = i
            while j < n and good[j]: j += 1
            if t[j - 1] - t[i] > 3: runs.append((i, j))
            i = j
        else:
            i += 1
    print(name, f'fps {fps:.2f}', 'runs:')
    for i, j in runs:
        v = np.gradient(filtfilt(*butter(2, 3, 'low', fs=fps), tx[i:j]), 1 / fps)
        print(f'  {t[i]:6.1f}-{t[j-1]:6.1f}s  tip x {tx[i]:.0f}->{tx[j-1]:.0f}  max|v| {np.abs(v).max():.0f}px/s  tscore {ts[i:j].mean():.2f} hscore {hs[i:j].mean():.2f}')
