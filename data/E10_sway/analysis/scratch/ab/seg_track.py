"""Per-segment hook tracking: fresh hook template inside each centred segment."""
import cv2, numpy as np, json
D = '%s.MOV'  # run from the folder holding the videos
FPS = 59.924

def sub(r, x, y):
    dx = dy = 0.0
    if 0 < x < r.shape[1] - 1:
        l, m, rr = r[y, x - 1], r[y, x], r[y, x + 1]; d = l - 2 * m + rr; dx = 0.5 * (l - rr) / d if d else 0
    if 0 < y < r.shape[0] - 1:
        l, m, rr = r[y - 1, x], r[y, x], r[y + 1, x]; d = l - 2 * m + rr; dy = 0.5 * (l - rr) / d if d else 0
    return x + dx, y + dy

c0 = cv2.VideoCapture(D % 'IMG_8434'); c0.set(1, int(116.8 * FPS))
ref = cv2.cvtColor(c0.read()[1], cv2.COLOR_BGR2GRAY)
TIP = ref[60:330, 880:1230]
HOOK0 = ref[720:900, 1120:1300]

out = {}
for name in ['IMG_8433', 'IMG_8434']:
    a = np.loadtxt(f'ab/{name}.csv', delimiter=',')
    ts = a[:, 3]; t = np.arange(len(ts)) / FPS
    g = ts > 0.65; segs = []; i = 0
    while i < len(g):
        if g[i]:
            j = i
            while j < len(g) and g[j]: j += 1
            if t[j - 1] - t[i] > 3: segs.append((i, j))
            i = j
        else:
            i += 1
    cap = cv2.VideoCapture(D % name)
    for (i, j) in segs:
        i0 = max(0, i - int(1.5 * FPS))
        # template from 1 s into the segment
        cap.set(1, min(j - 1, i + int(1.0 * FPS))); g1 = cv2.cvtColor(cap.read()[1], cv2.COLOR_BGR2GRAY)
        r = cv2.matchTemplate(g1[500:1050, 700:1750], HOOK0, cv2.TM_CCOEFF_NORMED)
        _, s0, _, l0 = cv2.minMaxLoc(r); hx0, hy0 = l0[0] + 700, l0[1] + 500
        T = g1[hy0:hy0 + 180, hx0:hx0 + 180]
        cap.set(1, i0); rows = []
        for k in range(i0, j):
            ok, f = cap.read()
            if not ok: break
            gg = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
            rt = cv2.matchTemplate(gg[0:500, 500:1600], TIP, cv2.TM_CCOEFF_NORMED); _, tsc, _, tl = cv2.minMaxLoc(rt)
            tx, _ = sub(rt, *tl); tx += 500
            y0, x0 = max(0, hy0 - 120), max(0, hx0 - 250)
            rh = cv2.matchTemplate(gg[y0:hy0 + 300, x0:hx0 + 430], T, cv2.TM_CCOEFF_NORMED); _, hsc, _, hl = cv2.minMaxLoc(rh)
            hx, hy = sub(rh, *hl); hx += x0; hy += y0
            rows.append((k / FPS, tx, tsc, hx, hy, hsc))
        key = f'{name}@{t[i]:.1f}'
        out[key] = rows
        rr = np.array(rows)
        print(f'{key:16s} init score {s0:.2f}  track score median {np.median(rr[i - i0:, 5]):.2f} min {rr[i - i0:, 5].min():.2f}')
json.dump(out, open('ab/segs.json', 'w'))
