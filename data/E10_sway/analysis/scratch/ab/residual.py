import json, numpy as np
from scipy.signal import butter, filtfilt
FPS = 59.924; PXMM = 4.5
d = json.load(open('ab/color.json'))
lp = lambda x, fc: filtfilt(*butter(2, fc, 'low', fs=FPS), x)
res = []
for key, v in d.items():
    if key == 'IMG_8434@0.0': continue          # clip start, no stop
    v = np.array(v); t = v[:, 0] - v[0, 0]
    from scipy.signal import medfilt
    good = v[:, 2] > 0.6
    tip = v[:, 1] / PXMM
    tip = np.interp(np.arange(len(tip)), np.flatnonzero(good), tip[good])
    tip = medfilt(tip, 9)
    final = np.median(tip[len(tip) // 2:])
    off = np.abs(tip - final) > 2.5
    k = np.flatnonzero(off[:int(0.6 * len(tip))]).max() + 1     # last frame still away from the end position
    vt = np.gradient(lp(tip, 4), 1 / FPS)
    vpk = np.abs(vt[max(0, k - int(1.0 * FPS)):k]).max()
    s = (v[:, 3] - v[:, 1]) / PXMM
    ok = np.isfinite(s); s = np.interp(np.arange(len(s)), np.flatnonzero(ok), s[ok])
    bp = filtfilt(*butter(2, [0.5, 2.0], 'band', fs=FPS), s)
    w = (t >= t[k] + 0.3) & (t < t[k] + 5.3)            # 5 s after the stop
    amp = 0.5 * (bp[w].max() - bp[w].min()); rms = np.sqrt(np.mean(bp[w] ** 2))
    # period from the band-passed signal
    x = bp[w] - bp[w].mean(); n = len(x); F = np.abs(np.fft.rfft(x * np.hanning(n), 16 * n)); f = np.fft.rfftfreq(16 * n, 1 / FPS)
    m = (f > 0.5) & (f < 2); T = 1 / f[m][np.argmax(F[m])]
    cond = 'ON ' if key.startswith('IMG_8434') else 'OFF'
    res.append((cond, key, t[k], vpk, amp, rms, T))
    print(f'{cond} {key:16s} stop@{t[k]:4.1f}s  vpk {vpk:5.1f} mm/s  residual {amp:4.2f} mm (rms {rms:4.2f})  T {T:4.2f}s  amp/v {amp/vpk*1000:5.1f} ms')
json.dump(res, open('ab/res.json', 'w'))
for c in ('OFF', 'ON '):
    a = np.array([[r[3], r[4], r[5]] for r in res if r[0] == c])
    print(c, f'n={len(a)}  vpk {a[:,0].mean():.1f}  residual {a[:,1].mean():.2f}±{a[:,1].std(ddof=1):.2f} mm  rms {a[:,2].mean():.2f}±{a[:,2].std(ddof=1):.2f}  amp/v {np.mean(a[:,1]/a[:,0])*1000:.1f}±{np.std(a[:,1]/a[:,0],ddof=1)*1000:.1f} ms')
