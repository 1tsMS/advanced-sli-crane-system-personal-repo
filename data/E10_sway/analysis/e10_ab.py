"""
E10 swing-sway A/B: input shaping off vs ZVD on (20 Nov 2026).

Pipeline (see README.md for the reasoning behind every step):
  1. tip track over each whole clip (template match) -> cached tip_track_<clip>.csv
  2. video <-> lift-log sync: match "boom moving" in the video to the swing encoder
  3. encoder: every swing release, when the motion really ends, how long it is held
  4. per centre stop: hook (bronze colour blob) minus tip, in mm, 0.5-2 Hz band-pass
  5. residual sway RMS / peak per trial, Welch + Mann-Whitney, figures

Run:  python e10_ab.py [--videos <folder with IMG_8433.MOV / IMG_8434.MOV>]
Needs: opencv-python, numpy, scipy, matplotlib.
"""
import argparse, csv, json, os
import cv2
import numpy as np
from scipy import stats
from scipy.signal import butter, filtfilt
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = [  # video, lift log, condition
    ('IMG_8433', 'lift_20261120_162126', 'off'),
    ('IMG_8434', 'lift_20261120_162334', 'on'),
]
HOOK_MM = 30.0                 # hook block = 30 mm cylinder (calipers)
BAND = (0.5, 2.0)              # Hz, pendulum band (T ~ 1.04 s); removes the ~8 s twist + drift
WIN = (0.3, 3.8)               # s after the encoder says the swing stopped (shortest hold is 3.9 s)
CENTRE_DEG = (340.0, 356.0)    # swing angle of the "boom towards camera" position
HOOK_HSV = ((12, 60, 40), (21, 170, 130))   # bronze hook; cardboard is brighter, board/weights grey
HOOK_ROI = (600, 1020, 900, 1600)           # y0, y1, x0, x1 in the 1080p frame
TIP_ROI = (0, 500, 400, 1700)


ZENODO_NAMES = {  # camera name -> name in the Zenodo video record
    'IMG_8433': 'e10_sway_shaper_off_lift_20261120_162126',
    'IMG_8434': 'e10_sway_shaper_on_lift_20261120_162334',
}


def video_path(folder, clip):
    path = os.path.join(folder, clip + '.MOV')
    if not os.path.exists(path) and clip in ZENODO_NAMES:
        path = os.path.join(folder, ZENODO_NAMES[clip] + '.MOV')
    return path


def tip_template(folder):
    """Load cell + tip housing patch from a still, centred frame (IMG_8434, 116.8 s)."""
    cap = cv2.VideoCapture(video_path(folder, 'IMG_8434'))
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(116.8 * cap.get(cv2.CAP_PROP_FPS)))
    g = cv2.cvtColor(cap.read()[1], cv2.COLOR_BGR2GRAY)
    return g[60:330, 880:1230]


def subpixel_x(r, x, y):
    """Parabola through the correlation peak and its two neighbours."""
    if 0 < x < r.shape[1] - 1:
        l, m, rr = r[y, x - 1], r[y, x], r[y, x + 1]
        d = l - 2 * m + rr
        if d: return x + 0.5 * (l - rr) / d
    return float(x)


def find_tip(gray, tmpl):
    y0, y1, x0, x1 = TIP_ROI
    r = cv2.matchTemplate(gray[y0:y1, x0:x1], tmpl, cv2.TM_CCOEFF_NORMED)
    _, score, _, (x, y) = cv2.minMaxLoc(r)
    return x0 + subpixel_x(r, x, y), score


def find_hook(frame):
    """Hook axis x = median of per-row (left+right)/2 of the bronze blob; also its width in px."""
    y0, y1, x0, x1 = HOOK_ROI
    hsv = cv2.cvtColor(frame[y0:y1, x0:x1], cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, *HOOK_HSV)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return np.nan, np.nan
    blob = lab == 1 + np.argmax(st[1:, 4])
    rows = [np.nonzero(row)[0] for row in blob]
    rows = [c for c in rows if len(c) > 60]          # cylinder body rows only (not knots / zip ties)
    if len(rows) < 15: return np.nan, np.nan
    mids = [(c.min() + c.max()) / 2 for c in rows]
    return x0 + float(np.median(mids)), float(np.median([c.max() - c.min() for c in rows]))


def full_tip_track(folder, clip, tmpl):
    """Step 1: tip x + match score for every frame (slow, so cached)."""
    out = os.path.join(HERE, f'tip_track_{clip}.csv')
    if os.path.exists(out):
        return np.loadtxt(out, delimiter=',')
    cap = cv2.VideoCapture(video_path(folder, clip)); rows = []
    while True:
        ok, f = cap.read()
        if not ok: break
        rows.append(find_tip(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), tmpl))
    a = np.array(rows)
    np.savetxt(out, a, delimiter=',', fmt='%.3f', header='tip_x_px,score')
    return a


def read_log(name):
    r = list(csv.DictReader(open(os.path.join(HERE, name + '.csv'))))
    col = lambda k, f=float: np.array([f(x[k]) for x in r])
    return col('t'), col('swing'), col('m1', int), col('shaping', int)


def releases(t, sw, m1):
    """Step 3: every swing release (m1 -> 0), when the encoder speed is really 0, and the hold time."""
    sp = np.abs(np.gradient(sw, t)); out = []
    for i in range(1, len(m1)):
        if m1[i] == 0 and m1[i - 1] != 0:
            j = i
            while j < len(sp) - 10 and not (sp[j:j + 10] < 0.5).all(): j += 1
            nxt = next((k for k in range(i + 1, len(m1)) if m1[k] != 0), len(m1) - 1)
            out.append(dict(t_rel=t[i], t_end=t[j], swing=sw[j], hold=t[nxt] - t[j]))
    return out


def staircase_half_period(t, sw, m1):
    """Spacing of the ZVD speed steps (3/4 -> 1/4 -> 0) = the T/2 the shaper actually used."""
    sp = np.abs(np.gradient(sw, t)); d = []
    for i in range(1, len(m1)):
        if m1[i] == 0 and m1[i - 1] != 0 and sp[i - 5:i].mean() > 10:
            seg, tt = sp[i - 5:i + 70], t[i - 5:i + 70]
            c1, c2, c3 = (tt[np.argmax(seg < lvl)] for lvl in (11.1, 6.35, 1.6))
            d += [c2 - c1, c3 - c2]
    return float(np.mean(d)), float(np.std(d)), len(d) // 2


def sync_offset(tip, fps, t, sw):
    """Step 2: video time = log time + offset. Moving = encoder speed > 1 deg/s vs tip-score changing."""
    tv = np.arange(len(tip)) / fps
    moving_log = np.abs(np.gradient(sw, t)) > 1
    moving_vid = np.convolve(np.abs(np.gradient(tip[:, 1])), np.ones(15) / 15, 'same') > 0.003
    best = max(((np.mean((np.interp(tv - o, t, moving_log.astype(float), left=0, right=0) > 0.5) == moving_vid), o)
                for o in np.arange(-6, 6, 0.02)))
    return best[1], best[0]


def track_window(folder, clip, tmpl, t0, t1):
    cap = cv2.VideoCapture(video_path(folder, clip)); fps = cap.get(cv2.CAP_PROP_FPS)
    k0 = int(round(t0 * fps)); cap.set(cv2.CAP_PROP_POS_FRAMES, k0); rows = []
    for k in range(k0, int(round(t1 * fps))):
        ok, f = cap.read()
        if not ok: break
        tx, ts = find_tip(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), tmpl)
        hx, w = find_hook(f)
        rows.append((k / fps, tx, ts, hx, w))
    return np.array(rows), fps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--videos', default='.')
    folder = ap.parse_args().videos
    tmpl = tip_template(folder)
    trials, staircase = [], None
    for clip, log, cond in CLIPS:
        t, sw, m1, shaping = read_log(log)
        tip = full_tip_track(folder, clip, tmpl)
        fps = cv2.VideoCapture(video_path(folder, clip)).get(cv2.CAP_PROP_FPS)
        off, agree = sync_offset(tip, fps, t, sw)
        on_from = t[np.argmax(shaping)] if shaping.any() else None
        print(f'{clip} ({cond}): sync offset {off:+.2f} s (agreement {agree:.2f}); shaping=1 from t={on_from}')
        if cond == 'on':
            staircase = staircase_half_period(t, sw, m1)
        for q in releases(t, sw, m1):
            if not (CENTRE_DEG[0] < q['swing'] < CENTRE_DEG[1]) or q['hold'] < WIN[1]:
                continue                                         # side stops and short jogs
            te = q['t_end'] + off
            a, vfps = track_window(folder, clip, tmpl, te - 0.5, te + WIN[1] + 0.2)
            tt = a[:, 0] - te
            pxmm = np.nanmedian(a[:, 4]) / HOOK_MM
            s = (a[:, 3] - a[:, 1]) / pxmm
            ok = np.isfinite(s) & (a[:, 2] > 0.5)
            s = np.interp(tt, tt[ok], s[ok])
            bp = filtfilt(*butter(2, BAND, 'band', fs=vfps), s)
            w = (tt >= WIN[0]) & (tt < WIN[1])
            y = bp[w] - bp[w].mean(); n = len(y)
            F = np.abs(np.fft.rfft(y * np.hanning(n), 32 * n)); fr = np.fft.rfftfreq(32 * n, 1 / vfps)
            band = (fr > BAND[0]) & (fr < BAND[1])
            trials.append(dict(cond=cond, clip=clip, log_t=round(q['t_end'], 2), video_t=round(te, 2),
                               swing_deg=round(q['swing'], 1), hold_s=round(q['hold'], 1),
                               px_per_mm=round(pxmm, 2), valid=round(float(ok[w].mean()), 2),
                               tip_score=round(float(np.median(a[w, 2])), 2),
                               peak_mm=round(float(0.5 * (bp[w].max() - bp[w].min())), 3),
                               rms_mm=round(float(np.sqrt(np.mean(bp[w] ** 2))), 3),
                               period_s=round(float(1 / fr[band][np.argmax(F[band])]), 3),
                               _t=tt.tolist(), _bp=bp.tolist()))
            x = trials[-1]
            print(f"  {cond:3s} log {x['log_t']:7.2f} s  swing {x['swing_deg']:5.1f}  {x['px_per_mm']} px/mm  "
                  f"peak {x['peak_mm']:.2f}  rms {x['rms_mm']:.2f} mm  T {x['period_s']:.3f} s")

    keys = [k for k in trials[0] if not k.startswith('_')]
    with open(os.path.join(HERE, 'trials.csv'), 'w', newline='') as f:
        wr = csv.DictWriter(f, keys); wr.writeheader(); wr.writerows({k: x[k] for k in keys} for x in trials)

    summary = {}
    for k in ('rms_mm', 'peak_mm'):
        a = np.array([x[k] for x in trials if x['cond'] == 'off']); b = np.array([x[k] for x in trials if x['cond'] == 'on'])
        p = stats.ttest_ind(a, b, equal_var=False).pvalue
        pu = stats.mannwhitneyu(a, b, alternative='greater').pvalue
        summary[k] = dict(off_mean=a.mean(), off_sd=a.std(ddof=1), n_off=len(a), on_mean=b.mean(), on_sd=b.std(ddof=1),
                          n_on=len(b), change_pct=100 * (b.mean() / a.mean() - 1), welch_p=p, mwu_p=pu)
        print(f"{k}: off {a.mean():.2f}±{a.std(ddof=1):.2f} (n={len(a)})  on {b.mean():.2f}±{b.std(ddof=1):.2f} (n={len(b)})"
              f"  {summary[k]['change_pct']:+.0f} %  Welch p={p:.4f}  MWU p={pu:.4f}")
    T = np.mean([x['period_s'] for x in trials if x['cond'] == 'off'])
    h, hsd, nst = staircase
    summary['pendulum'] = dict(T_s=T, L_eff_mm=9810 * (T / (2 * np.pi)) ** 2, shaper_half_period_s=h,
                               shaper_half_period_sd=hsd, shaper_L_mm=9810 * (h / np.pi) ** 2, n_releases=nst,
                               half_period_ratio=h / (T / 2))
    print(f"pendulum T {T:.3f} s (L_eff {summary['pendulum']['L_eff_mm']:.0f} mm); shaper T/2 {h:.3f}±{hsd:.3f} s "
          f"(L {summary['pendulum']['shaper_L_mm']:.0f} mm), ratio {h / (T / 2):.3f}")
    json.dump(summary, open(os.path.join(HERE, 'summary.json'), 'w'), indent=1)
    figures(trials, summary)


def figures(trials, summary):
    plt.rcParams.update({'font.size': 10, 'font.family': 'serif'})
    C = {'off': '#b0413e', 'on': '#2f6690'}
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={'width_ratios': [2.4, 1]})
    g = np.arange(WIN[0], WIN[1], 1 / 60); env = {'off': [], 'on': []}
    for x in trials:
        t, b = np.array(x['_t']), np.array(x['_bp']); m = (t >= 0) & (t <= WIN[1])
        a1.plot(t[m], b[m], color=C[x['cond']], alpha=.3, lw=.9); env[x['cond']].append(np.interp(g, t, b))
    for c, lab in (('off', 'shaping off'), ('on', 'ZVD on')):
        a = np.array(env[c])
        e = filtfilt(*butter(2, 0.8, 'low', fs=60), np.sqrt((a ** 2).mean(0))) * np.sqrt(2)
        a1.plot(g, e, color=C[c], lw=2.2, label=f'{lab} (n={len(a)}), RMS envelope'); a1.plot(g, -e, color=C[c], lw=2.2)
    a1.axhline(0, color='k', lw=.5); a1.axvspan(0, WIN[0], color='0.92', lw=0); a1.set_xlim(0, WIN[1])
    a1.set_xlabel('time after the swing stops (s, from encoder)'); a1.set_ylabel('hook sway (mm)')
    a1.legend(fontsize=8, loc='upper right', frameon=False)
    for i, c in enumerate(('off', 'on')):
        x = np.array([q['rms_mm'] for q in trials if q['cond'] == c])
        a2.bar(i, x.mean(), yerr=x.std(ddof=1), color=C[c], alpha=.8, capsize=4, width=.6)
        a2.scatter(np.full(len(x), i) + np.linspace(-.13, .13, len(x)), x, color='k', s=12, zorder=3)
    s = summary['rms_mm']
    a2.set_xticks([0, 1]); a2.set_xticklabels(['off', 'ZVD on'])
    a2.set_ylabel(f'residual sway RMS, {WIN[0]}-{WIN[1]} s (mm)')
    a2.set_title(f"{s['change_pct']:+.0f} %  (Welch p = {s['welch_p']:.3f})", fontsize=10)
    for ax in (a1, a2):
        ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
    plt.tight_layout(); plt.savefig(os.path.join(HERE, 'E10_sway_ab.png'), dpi=200); plt.close()

    fig, axs = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
    for ax, (clip, log, cond) in zip(axs, CLIPS):
        t, sw, m1, _ = read_log(log)
        for q in releases(t, sw, m1):
            m = (t > q['t_rel'] - 1.0) & (t < q['t_rel'] + 1.5)
            ax.plot(t[m] - q['t_rel'], np.abs(np.gradient(sw[m], t[m])), lw=1)
        ax.set_title(f'shaping {cond}: |swing speed| around each release (encoder, 50 Hz)', fontsize=10)
        ax.set_ylabel('deg/s'); ax.grid(alpha=.3)
    axs[1].set_xlabel('s from release (m1 -> 0)')
    plt.tight_layout(); plt.savefig(os.path.join(HERE, 'encoder_staircase.png'), dpi=150); plt.close()


if __name__ == '__main__':
    main()
