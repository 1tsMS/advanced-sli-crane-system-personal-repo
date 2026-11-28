"""E10 final: stops from the swing encoder (CSV), hook = bronze colour blob, tip = template."""
import cv2, numpy as np, json
from scipy.signal import butter, filtfilt
from scipy import stats
D = '%s.MOV'  # run from the folder holding the videos
FPS = 59.924; PXMM = 4.5; W0, W1 = 0.3, 3.8
sync = json.load(open('ab/sync.json'))
c0 = cv2.VideoCapture(D % 'IMG_8434'); c0.set(1, int(116.8 * FPS))
TIP = cv2.cvtColor(c0.read()[1], cv2.COLOR_BGR2GRAY)[60:330, 880:1230]

def track(vid, t0, t1):
    cap = cv2.VideoCapture(D % vid); cap.set(1, int(round(t0 * FPS))); rows = []
    for k in range(int(round(t0 * FPS)), int(round(t1 * FPS))):
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        r = cv2.matchTemplate(g[0:500, 400:1700], TIP, cv2.TM_CCOEFF_NORMED); _, ts, _, tl = cv2.minMaxLoc(r)
        x, y = tl; dx = 0.0
        if 0 < x < r.shape[1] - 1:
            l, m, rr = r[y, x - 1], r[y, x], r[y, x + 1]; d = l - 2 * m + rr; dx = 0.5 * (l - rr) / d if d else 0
        tx = 400 + x + dx
        h = cv2.cvtColor(f[600:1020, 900:1600], cv2.COLOR_BGR2HSV)
        msk = cv2.morphologyEx(cv2.inRange(h, (12, 60, 40), (21, 170, 130)), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(msk)
        hx = wd = np.nan
        if n > 1:
            b = 1 + np.argmax(st[1:, 4]); bm = lab == b
            cols = [np.nonzero(row)[0] for row in bm]
            mids = [(c.min() + c.max()) / 2 for c in cols if len(c) > 60]
            ws = [c.max() - c.min() for c in cols if len(c) > 60]
            if len(mids) >= 15: hx = 900 + np.median(mids); wd = np.median(ws)
        rows.append((k / FPS, tx, ts, hx, wd))
    return np.array(rows)

trials = []
for vid, cond in [('IMG_8433', 'off'), ('IMG_8434', 'on')]:
    off = sync[vid]['offset']
    for q in sync[vid]['rel']:
        if not (340 < q['swing'] < 356) or q['hold'] < W1: continue     # centre stops, held long enough
        te = q['t_end'] + off                      # motion end in video time
        a = track(vid, te - 0.5, te + W1 + 0.2)
        t = a[:, 0] - te
        s = (a[:, 3] - a[:, 1]) / PXMM
        ok = np.isfinite(s) & (a[:, 2] > 0.5)
        s = np.interp(t, t[ok], s[ok])
        bp = filtfilt(*butter(2, [0.5, 2.0], 'band', fs=FPS), s)
        w = (t >= W0) & (t < W1)
        trials.append(dict(cond=cond, vid=vid, t_log=q['t_end'], t_vid=te, swing=q['swing'],
                           valid=float(ok[w].mean()), tscore=float(np.median(a[w, 2])), width=float(np.nanmedian(a[w, 4])),
                           peak=float(0.5 * (bp[w].max() - bp[w].min())), rms=float(np.sqrt(np.mean(bp[w] ** 2))),
                           t=t.tolist(), bp=bp.tolist()))
        x = trials[-1]
        print(f"{cond:3s} log {q['t_end']:6.2f}s video {te:6.1f}s swing {q['swing']:5.1f}  valid {x['valid']:.2f} tscore {x['tscore']:.2f} width {x['width']:.0f}px  peak {x['peak']:.2f} rms {x['rms']:.2f} mm")
json.dump(trials, open('ab/final.json', 'w'))
for k in ('peak', 'rms'):
    a = np.array([x[k] for x in trials if x['cond'] == 'off']); b = np.array([x[k] for x in trials if x['cond'] == 'on'])
    _, p = stats.ttest_ind(a, b, equal_var=False); _, pu = stats.mannwhitneyu(a, b, alternative='greater')
    print(f"{k}: off {a.mean():.2f}±{a.std(ddof=1):.2f} (n={len(a)})  on {b.mean():.2f}±{b.std(ddof=1):.2f} (n={len(b)})  change {100*(b.mean()/a.mean()-1):+.0f}%  Welch p={p:.3f}  MWU p={pu:.3f}")
