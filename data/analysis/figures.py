"""Result figures v2: bigger, simpler. Vector PDFs into the LaTeX figures folder."""
import sys, os, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from common import load, holds

HERE = os.path.dirname(__file__)
FIG = os.path.join(HERE, "out")
os.makedirs(FIG, exist_ok=True)
R = json.load(open(os.path.join(HERE, "results.json")))
TRIES = json.load(open(os.path.join(HERE, "e5_tries.json")))
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman"], "mathtext.fontset": "stix",
    "font.size": 11, "axes.titlesize": 11.5, "axes.labelsize": 11, "legend.fontsize": 10,
    "xtick.labelsize": 10, "ytick.labelsize": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 0.8, "lines.linewidth": 1.6, "pdf.fonttype": 42, "axes.titleweight": "bold",
    "axes.titlelocation": "left",
})
COL = {"R": "#C0392B", "P": "#1F5FA8", "S": "#2E8B57"}
LAB = {"R": "Reactive", "P": "Predictive", "S": "Speed-aware"}
GREY = "#7f8c8d"
W = 6.3


def save(fig, name):
    fig.savefig(os.path.join(FIG, name), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("wrote", name)


# ---------- E1: raw vs filtered, stacked ----------
d = load("20261117_163153")
t = d["t"]; raw = d["imuRaw"]; filt = d["boom"]
t_on = 33.7
base = np.nanmedian(filt[t > 40])
fig, (a, b) = plt.subplots(2, 1, figsize=(W, 4.4), sharex=True, gridspec_kw={"height_ratios": [1.15, 1], "hspace": 0.32})
for ax in (a, b):
    ax.axvspan(t[0], t_on, color=GREY, alpha=0.12, lw=0)
a.plot(t, raw, color="#9aa4a8", lw=0.7)
spk = np.abs(raw - base) > 3
a.plot(t[spk], raw[spk], "o", ms=3.2, color=COL["R"], mec="none")
a.set_ylim(-10, 100)
a.set_ylabel("Raw angle (°)")
a.set_title(f"(a) Raw IMU reading: {int(spk[t > t_on].sum())} corrupt readings (red)")
b.text(2, base + 1.1, "12 V off", color=GREY)
b.text(t_on + 2, base + 1.1, "12 V on, stepper drivers holding", color=GREY)
b.plot(t, filt, color=COL["P"], lw=1.8)
b.set_ylim(base - 1.5, base + 1.5)
b.axhline(base, color=GREY, lw=0.6, ls=":")
on = t > t_on
p2p = np.nanmax(filt[on]) - np.nanmin(filt[on])
b.set_title(f"(b) Filtered angle used by the SLI: within {p2p:.2f}° peak-to-peak")
b.set_ylabel("SLI angle (°)")
b.set_xlabel("Time (s)")
b.set_xlim(t[0], t[-1])
save(fig, "e1_noise_faults.pdf")

# ---------- E2 / E7: boom angle ----------
e2 = R["e2"]
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 3.1), gridspec_kw={"width_ratios": [1, 1.35], "wspace": 0.3})
ref = np.array([x["ref"] for x in e2]); imu = np.array([x["imu"] for x in e2])
a.plot([0, 55], [0, 55], color=GREY, lw=1, ls="--", label="perfect agreement")
a.scatter(ref, imu, s=36, color=COL["P"], zorder=3, label="IMU reading (21 holds)")
a.set_xlim(0, 55); a.set_ylim(0, 55)
a.set_xlabel("Inclinometer angle (°)")
a.set_ylabel("IMU boom angle (°)")
a.set_title("(a) IMU vs inclinometer")
a.legend(frameon=False, loc="upper left", fontsize=9.5)
a.text(54, 3, f"largest difference {np.max(np.abs(imu - ref)):.2f}°\n(phone resolution ±0.5°)", ha="right", fontsize=9.5)
d = load("20261119_164258")
ok = d["state"] != "FAULT"
tt, bb = d["t"][ok], d["boom"][ok]
b.plot(tt / 60, bb, color=COL["P"], lw=1.0)
for tgt, lvl in ((5, 5.17), (20, 20.31)):
    b.axhline(lvl, color=COL["R"], lw=1.0, ls="--")
v5 = [x["mean"] for x in R["e11"] if x["target"] == 5]; v20 = [x["mean"] for x in R["e11"] if x["target"] == 20]
b.text(tt[-1] / 60 * 1.01, 20.31, f"20°: 7 returns\nwithin {max(v20) - min(v20):.2f}°", va="center", fontsize=9.5, color=COL["R"])
b.text(tt[-1] / 60 * 1.01, 5.17, f"5°: 7 returns\nwithin {max(v5) - min(v5):.2f}°", va="center", fontsize=9.5, color=COL["R"])
b.set_xlim(0, tt[-1] / 60 * 1.32)
b.set_ylim(-2, 26)
b.set_xlabel("Time (min)")
b.set_ylabel("Boom angle (°)")
b.set_title("(b) Repeated returns to 5° and 20°")
save(fig, "e2_boom_angle.pdf")

# ---------- E3: bigger ----------
e3 = R["e3"]
fig, (a, b) = plt.subplots(1, 2, figsize=(W, 3.1), gridspec_kw={"width_ratios": [1, 1.25], "wspace": 0.3})
tr = np.array([x["true"] for x in e3]); ld = np.array([x["load"] for x in e3]); rw = np.array([x["raw"] for x in e3])
bm = np.array([x["boom"] for x in e3])
a.plot([0.15, 0.9], [0.15, 0.9], color=GREY, lw=1, ls="--", label="perfect")
a.scatter(tr, rw, s=26, facecolor="none", edgecolor=GREY, linewidth=1, label="uncorrected")
a.scatter(tr, ld, s=26, color=COL["P"], label="angle-corrected")
a.set_xlabel("True mass (kg)"); a.set_ylabel("Measured load (kg)")
a.set_title("(a) Measured vs true mass")
a.legend(frameon=False, loc="upper left", fontsize=9.5)
a.set_xlim(0.15, 0.9); a.set_ylim(0.15, 0.9)
for mass in sorted(set(tr)):
    s = tr == mass; o = np.argsort(bm[s])
    b.plot(bm[s][o], 100 * (rw[s][o] - mass) / mass, color=GREY, lw=1, marker="o", ms=3.5, mfc="white")
    b.plot(bm[s][o], 100 * (ld[s][o] - mass) / mass, color=COL["P"], lw=1.2, marker="o", ms=3.8)
b.axhspan(-2, 2, color=COL["S"], alpha=0.12, lw=0)
b.axhline(0, color="k", lw=0.6)
b.text(42, 2.6, "±2 %", fontsize=9.5, color=COL["S"], ha="right")
b.text(26, -15, "uncorrected", fontsize=10, color=GREY)
b.text(1, -4.2, "corrected (5 masses)", fontsize=10, color=COL["P"])
b.set_xlabel("Boom angle (°)"); b.set_ylabel("Load error (%)")
b.set_title("(b) Error vs boom angle")
b.set_ylim(-18, 4)
save(fig, "e3_load_accuracy.pdf")

# ---------- E5 (a): example traces ----------
fig, a = plt.subplots(figsize=(W, 3.1))
examples = {"R": "20261119_145752", "P": "20261119_150009", "S": "20261119_150309"}
for m, lid in examples.items():
    tr_ = next(x for x in TRIES if x["lift"] == lid and x["t0"] < 0.5)
    d = load(lid)
    ok = (d["state"] != "FAULT") & (d["pct"] < 900)
    tt = d["t"] - tr_["t1"]
    w = ok & (tt > -7) & (tt < 2.5)
    a.plot(tt[w], d["pct"][w], color=COL[m], lw=2.0, label=f"{LAB[m]}: peak {tr_['peak']:.1f} %")
a.axhspan(100, 102, color=COL["R"], alpha=0.08, lw=0)
a.axhline(100, color="k", lw=0.9, ls="--")
a.axhline(90, color=GREY, lw=0.7, ls=":")
a.axvline(0, color=GREY, lw=0.7)
a.text(-6.9, 100.3, "rated capacity (cut level 100 %)", fontsize=9.5, va="bottom")
a.text(-6.9, 90.3, "warning 90 %", fontsize=9.5, va="bottom", color=GREY)
a.text(0.1, 85.6, "SLI stops\nboom up", fontsize=9.5, color=GREY)
a.set_ylim(85, 102); a.set_xlim(-7, 2.5)
a.set_xlabel("Time from the stop (s)"); a.set_ylabel("Load (% of rated capacity)")
a.legend(loc="upper left", bbox_to_anchor=(0.0, 0.88), frameon=False)
save(fig, "e5_traces.pdf")

# ---------- E5 (b): grouped bars rule x speed ----------
fig, a = plt.subplots(figsize=(W, 3.4))
groups = [("medium", lambda v: v < 3.0, "medium speed\n(about 2 °/s)"), ("fast", lambda v: v >= 3.0, "fast\n(about 4.5 °/s)")]
xbase = {"medium": 0, "fast": 1}
wbar = 0.25
rng = np.random.default_rng(1)
for gi, (g, sel, glabel) in enumerate(groups):
    for k, m in enumerate("RPS"):
        pk = np.array([x["peak"] for x in TRIES if x["mode"] == m and sel(x["speed"])])
        x0 = gi + (k - 1) * wbar
        a.bar(x0, pk.mean() - 96, bottom=96, width=wbar * 0.85, color=COL[m], alpha=0.30, edgecolor=COL[m], lw=1.2,
              label=LAB[m] if gi == 0 else None)
        a.scatter(x0 + rng.uniform(-0.06, 0.06, len(pk)), pk, s=20, color=COL[m], zorder=3)
        over = int((pk > 100).sum())
        a.text(x0, 101.65, f"{over}/{len(pk)}", ha="center", fontsize=9.5, color=COL[m] if over else "k")
a.axhline(100, color="k", lw=1.0, ls="--")
a.axhspan(100, 102, color=COL["R"], alpha=0.07, lw=0)
a.text(1.48, 100.08, "rated capacity", fontsize=9.5, ha="right", va="bottom")
a.text(-0.42, 101.65, "over 100 %:", fontsize=9.5, ha="right")
a.set_xticks([0, 1]); a.set_xticklabels([g[2] for g in groups])
a.set_xlim(-0.75, 1.5); a.set_ylim(96, 102)
a.set_ylabel("Peak load of each approach (%)")
a.legend(loc="lower left", ncol=3, frameon=False)
save(fig, "e5_cut_rules.pdf")

for f in ["e1_noise_faults", "e2_boom_angle", "e3_load_accuracy", "e5_traces", "e5_cut_rules"]:
    import pymupdf
    pymupdf.open(os.path.join(FIG, f + ".pdf"))[0].get_pixmap(dpi=150).save(os.path.join(HERE, f + ".png"))
