"""Figure: jitter drops on identical performances, not across singers."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams["font.family"] = "DejaVu Sans"
GREEN, RUST, TEAL, INK, MUTED = "#1B4332", "#B34A32", "#4A7C7E", "#16181D", "#6B6B6B"
OUT = "figures/deck/fig_jitter.png"

rows = json.load(open("results/selfcover_paired.json"))
pairs = json.load(open("results/jitter_glide_pairs.json"))

# per-window jitter values
import sys
sys.path.insert(0, "analysis")
from selfcover_paired import metrics, REAL, AI, OFFSET

data = []
for rs in range(20, 195, 10):
    a = metrics(REAL, rs); b = metrics(AI, rs + OFFSET)
    if a and b:
        data.append((rs, a["jitter"], b["jitter"]))

fig, ax = plt.subplots(1, 2, figsize=(11.2, 3.8), dpi=220, gridspec_kw={"width_ratios": [1.15, 1]})
fig.patch.set_alpha(0)
for a in ax:
    a.set_facecolor("none")
    for sp in ("top", "right"):
        a.spines[sp].set_visible(False)
    a.tick_params(colors=MUTED, labelsize=8)

# left: dumbbell
xs = np.arange(len(data))
for i, (sec, r, c) in enumerate(data):
    ax[0].plot([i, i], [r, c], color=MUTED, lw=0.8, alpha=0.5, zorder=1)
ax[0].scatter(xs, [d[1] for d in data], s=34, color=GREEN, zorder=3, label="her real recording")
ax[0].scatter(xs, [d[2] for d in data], s=34, color=RUST, zorder=3, label="AI self-conversion")
ax[0].set_xticks(xs[::3]); ax[0].set_xticklabels([int(data[i][0]) for i in range(0, len(data), 3)], fontsize=7.5)
ax[0].set_xlabel("Window start (s)", fontsize=8.5, color=MUTED)
ax[0].set_ylabel("Pitch jitter (cents)", fontsize=8.5, color=MUTED)
ax[0].set_title("Same performance, same singer, only the model differs", fontsize=9.5, color=INK, loc="left")
ax[0].legend(frameon=False, fontsize=7.6, loc="upper right")

# right: effect sizes with p
labels = ["Self-conversion\n(n=14)", "Our model Y vs S\n(n=12)", "Different singers\n(B vs S, control)"]
vals = [rows["jitter"]["median_delta_pct"], pairs["Y_vs_S"]["jitter_delta_pct"], pairs["B_vs_S"]["jitter_delta_pct"]]
ps = [rows["jitter"]["p_wilcoxon"], pairs["Y_vs_S"]["jitter_p"], pairs["B_vs_S"]["jitter_p"]]
colors = [RUST, TEAL, MUTED]
bars = ax[1].barh(range(3), vals, color=colors, height=0.55)
ax[1].axvline(0, color=INK, lw=0.8)
ax[1].set_yticks(range(3)); ax[1].set_yticklabels(labels, fontsize=7.8)
ax[1].invert_yaxis()
for i, (v, p) in enumerate(zip(vals, ps)):
    ax[1].text(1.5, i, "%+.1f%%   p=%.3f" % (v, p), va="center", ha="left",
               fontsize=7.8, color=INK)
ax[1].set_xlim(-42, 30)
ax[1].set_xlabel("Change in pitch jitter", fontsize=8.5, color=MUTED)
ax[1].set_title("Effect appears only on identical performances", fontsize=9.5, color=INK, loc="left")

fig.tight_layout()
fig.savefig(OUT, transparent=True)
print("wrote", OUT)
