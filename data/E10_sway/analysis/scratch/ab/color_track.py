"""Hook = bronze colour blob (row-wise mid-points), tip = template. Per centred segment."""
import cv2, numpy as np, json
D = '%s.MOV'  # run from the folder holding the videos
FPS = 59.924
segs = json.load(open('ab/segs.json'))   # reuse segment frame ranges + tip track
out = {}
caps = {}
for key, rows in segs.items():
    name = key.split('@')[0]
    rows = np.array(rows)
    cap = caps.setdefault(name, cv2.VideoCapture(D % name))
    k0 = int(round(rows[0, 0] * FPS)); cap.set(1, k0)
    res = []
    for r in rows:
        ok, f = cap.read()
        if not ok: break
        roi = f[620:1000, 950:1500]
        h = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        m = cv2.inRange(h, (12, 60, 40), (21, 170, 130))
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab, st, cen = cv2.connectedComponentsWithStats(m)
        if n < 2: res.append((r[0], r[1], r[2], np.nan, np.nan, np.nan)); continue
        b = 1 + np.argmax(st[1:, 4])
        bm = (lab == b)
        cols = [np.nonzero(row)[0] for row in bm]
        mids = [(c.min() + c.max()) / 2 for c in cols if len(c) > 60]
        wid = [c.max() - c.min() for c in cols if len(c) > 60]
        if len(mids) < 15: res.append((r[0], r[1], r[2], np.nan, np.nan, st[b, 4])); continue
        res.append((r[0], r[1], r[2], 950 + np.median(mids), np.median(wid), st[b, 4]))
    out[key] = res
    a = np.array(res)
    print(f'{key:16s} valid {np.mean(np.isfinite(a[:,3])):.2f}  width px {np.nanmedian(a[:,4]):.0f} (sd {np.nanstd(a[:,4]):.1f})  area {np.nanmedian(a[:,5]):.0f}')
json.dump({k: [[float(x) for x in r] for r in v] for k, v in out.items()}, open('ab/color.json', 'w'))
