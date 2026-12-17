"""Baseline predictive SLI cut-off and recovery figure for HardwareX validation."""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
from common import load  # noqa: E402

OUT_REPO = os.path.join(HERE, "out")
OUT_PAPER = os.path.abspath(os.path.join(HERE, "..", "..", "..", "papers", "paper2_testbed"))
os.makedirs(OUT_REPO, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "mathtext.fontset": "stix",
    "font.size": 10.5,
    "axes.titlesize": 11.0,
    "axes.labelsize": 10.5,
    "legend.fontsize": 9.2,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.8,
    "lines.linewidth": 1.6,
    "pdf.fonttype": 42,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
})

BLUE = "#1F5FA8"
RED = "#C0392B"
GREEN = "#2E8B57"
AMBER = "#D35400"
GREY = "#7f8c8d"


def main():
    d = load("20261119_152103")
    t = d["t"]
    m = (t >= 79.35) & (t <= 99.45)
    tw = t[m] - 79.35
    pct = d["pct"][m]
    boom = d["boom"][m]
    blk = d["blocked"][m].astype(int)
    m2 = d["m2"][m].astype(int)
    st = d["state"][m]

    up_blk = ((blk & 8) != 0).astype(float)
    cut_mask = st == "CUT"

    fig, (ax1, ax2, ax3) = plt.subplots(
        3, 1, figsize=(6.3, 5.9), sharex=True,
        gridspec_kw={"height_ratios": [1.0, 1.15, 1.0], "hspace": 0.34},
    )

    # Shade latched CUT zone across all 3 panels
    if np.any(cut_mask):
        idx = np.where(cut_mask)[0]
        t_c0, t_c1 = tw[idx[0]], tw[idx[-1]]
        for ax in (ax1, ax2, ax3):
            ax.axvspan(t_c0, t_c1, color=RED, alpha=0.10, lw=0)

    # Panel (a): Boom angle (single scale)
    ax1.plot(tw, boom, color=BLUE, lw=1.8)
    ax1.set_ylabel("Boom angle (deg)")
    ax1.set_ylim(19.0, 38.8)
    ax1.set_title("(a) Boom elevation during test (0.84 kg hook load, 10 mm extension)")
    ax1.annotate(
        "Boom arrested at ~35.2 deg\nwhen pre-cut triggers",
        xy=(5.75, 35.1), xytext=(0.45, 34.4),
        arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9),
        fontsize=8.6, color="#222222",
    )
    ax1.annotate(
        "Operator lowers\nboom to recover",
        xy=(17.0, 33.2), xytext=(11.2, 23.0),
        arrowprops=dict(arrowstyle="->", color=GREEN, lw=0.9),
        fontsize=8.8, color=GREEN, fontweight="bold",
    )

    # Panel (b): Load % (single scale)
    ax2.axhline(90.0, color=AMBER, lw=1.0, ls="--")
    ax2.axhline(100.0, color=RED, lw=1.1, ls="--")
    ax2.text(0.25, 100.45, "CUT threshold (100%)", color=RED, fontsize=8.8, fontweight="bold")
    ax2.text(19.75, 90.45, "WARN threshold (90%)", color=AMBER, fontsize=8.8, fontweight="bold", ha="right")
    ax2.plot(tw, pct, color=BLUE, lw=1.8)
    ax2.set_ylabel("Rated load (%)")
    ax2.set_ylim(88.5, 102.8)
    ax2.set_title("(b) Rated capacity percentage (drops below 98% clears CUT)")

    i_p1 = np.argmax(pct[:320])
    ax2.annotate(
        f"Predictive stop\n{pct[i_p1]:.1f}% (<100%)",
        xy=(tw[i_p1], pct[i_p1]), xytext=(tw[i_p1] - 2.4, 91.4),
        arrowprops=dict(arrowstyle="->", color=GREY, lw=0.9),
        fontsize=8.8, color="#222222",
    )
    i_c0 = np.where(cut_mask)[0][0]
    ax2.annotate(
        f"CUT latched ({pct[i_c0]:.1f}%)",
        xy=(tw[i_c0], pct[i_c0]), xytext=(tw[i_c0] - 4.8, 94.0),
        arrowprops=dict(arrowstyle="->", color=RED, lw=0.9),
        fontsize=8.8, color=RED, fontweight="bold",
    )

    # Panel (c): Boom command and selective Up-cut vs free Down recovery
    ax3.fill_between(tw, 0, up_blk, step="post", color=RED, alpha=0.25, label="SLI blocks Boom Up")
    ax3.step(tw, m2, where="post", color=BLUE, lw=1.8, label="Boom cmd (+1 Up, -1 Down)")
    ax3.axhline(0, color=GREY, lw=0.7)
    ax3.set_ylim(-1.78, 1.32)
    ax3.set_yticks([-1, 0, 1])
    ax3.set_yticklabels(["Down (-1)", "Stop (0)", "Up (+1)"])
    ax3.set_ylabel("Command / cut")
    ax3.set_xlabel("Elapsed time from t = 79.35 s in lift_20261119_152103.csv (s)")
    ax3.set_xlim(tw[0], tw[-1])
    ax3.set_title("(c) Boom command vs. selective SLI cut (Up blocked, Down allowed)")
    ax3.legend(loc="lower left", frameon=False, ncol=2)
    ax3.annotate(
        "Boom Down remains free\nduring CUT to lower load",
        xy=(16.5, -1.0), xytext=(10.2, -0.52),
        arrowprops=dict(arrowstyle="->", color=GREEN, lw=1.0),
        fontsize=8.5, color=GREEN, fontweight="bold", va="center",
    )

    for out_dir in (OUT_REPO, OUT_PAPER):
        if not os.path.isdir(out_dir):
            continue
        out_path = os.path.join(out_dir, "sli_baseline_cut.pdf")
        fig.savefig(out_path, bbox_inches="tight", pad_inches=0.04)
        print("wrote", out_path)
    fig.savefig(os.path.join(OUT_REPO, "sli_baseline_cut.png"), dpi=220, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


if __name__ == "__main__":
    main()
