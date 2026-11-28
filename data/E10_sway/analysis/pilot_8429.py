"""
E10 pilot clip IMG_8429 (20 Nov 2026, 1080p30, camera looking along the boom, box load, hand pushes).
Gives the pendulum period T, L_eff = g (T / 2 pi)^2, damping, and shows the slow box-twist mode.

Run:  python pilot_8429.py [--video <path to IMG_8429.MOV>]
"""
import argparse, os
import cv2
import numpy as np
from scipy.signal import butter, filtfilt, find_peaks
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK_MM = 30.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video', default='e10_slowmo_trial.MOV')
    cap = cv2.VideoCapture(ap.parse_args().video); fps = cap.get(cv2.CAP_PROP_FPS)

    # tip reference: grey patch around the cyan tip housing in frame 0 (the cyan centroid alone jitters 6.5 px)
    ok, f0 = cap.read()
    cyan = cv2.inRange(cv2.cvtColor(f0[:500], cv2.COLOR_BGR2HSV), (80, 80, 80), (105, 255, 255))
    n, _, st, cen = cv2.connectedComponentsWithStats(cyan)
    cx, cy = map(int, cen[1 + np.argmax(st[1:, 4])])
    tmpl = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY)[cy - 120:cy + 120, cx - 140:cx + 140]
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

    hx, hy = 985.0, 650.0            # hook start guess, then follows itself
    rows = []
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        r = cv2.matchTemplate(g[:600], tmpl, cv2.TM_CCOEFF_NORMED); _, _, _, (x, y) = cv2.minMaxLoc(r)
        l, m, rr = r[y, x - 1], r[y, x], r[y, x + 1]; tx = x + 0.5 * (l - rr) / (l - 2 * m + rr)
        # hook: brown cylinder (vertical axis), per-row mid-points in a window around the last position
        y0, x0 = int(hy - 130), int(hx - 160)
        br = cv2.inRange(cv2.cvtColor(f[y0:y0 + 260, x0:x0 + 320], cv2.COLOR_BGR2HSV), (5, 50, 40), (25, 200, 170))
        mids, ws, ys = [], [], []
        for yy, row in enumerate(br):
            xs = np.nonzero(row)[0]
            if len(xs) > 90 and xs.max() - xs.min() > 100 and len(xs) > 0.85 * (xs.max() - xs.min()):
                mids.append((xs.min() + xs.max()) / 2); ws.append(xs.max() - xs.min()); ys.append(yy)
        w = np.nan
        if len(mids) > 20:
            hx, hy, w = x0 + np.median(mids), y0 + np.median(ys), np.median(ws)
        rows.append((len(rows) / fps, tx, hx, w))
    a = np.array(rows); t = a[:, 0]
    pxmm = np.nanmedian(a[:, 3]) / HOOK_MM
    s = (a[:, 2] - a[:, 1]) / pxmm; s -= np.median(s)
    fast = filtfilt(*butter(2, [0.6, 2.0], 'band', fs=fps), s)     # pendulum
    slow = filtfilt(*butter(2, 0.3, 'low', fs=fps), s)            # box twist (~8 s)

    m = t > 61.5                                                   # clean ring-down at the end of the clip
    p, _ = find_peaks(fast[m], distance=20)
    tp, A = t[m][p], fast[m][p]
    T = np.mean(np.diff(tp)); A = A[A > 0]
    zeta = np.mean(np.log(A[:-1] / A[1:])) / (2 * np.pi)
    print(f'scale {pxmm:.2f} px/mm (hook width {np.nanmedian(a[:, 3]):.0f} px, sd {np.nanstd(a[:, 3]):.1f})')
    print(f'pendulum peaks at {np.round(tp, 2)} s -> T = {T:.3f} s, L_eff = {9810 * (T / 2 / np.pi) ** 2:.0f} mm, zeta ~ {zeta:.3f}')
    np.savetxt(os.path.join(HERE, 'pilot_8429_track.csv'), np.column_stack([a, s]), delimiter=',', fmt='%.3f',
               header='t_s,tip_x_px,hook_x_px,hook_width_px,sway_mm')

    fig, ax = plt.subplots(3, 1, figsize=(12, 8), sharex=True)
    ax[0].plot(t, s, lw=.6); ax[0].set_ylabel('hook - tip (mm)')
    ax[1].plot(t, slow); ax[1].set_ylabel('< 0.3 Hz: box twist (mm)')
    ax[2].plot(t, fast); ax[2].set_ylabel('0.6-2 Hz: pendulum (mm)'); ax[2].set_xlabel('time (s)')
    for x in ax: x.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(os.path.join(HERE, 'pilot_8429_sway.png'), dpi=100)


if __name__ == '__main__':
    main()
