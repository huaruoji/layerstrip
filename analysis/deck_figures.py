"""Deck figures v2: English labels, transparent background, unified palette."""
import json, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_io import decode
import parselmouth
from parselmouth.praat import call

rcParams["font.family"] = "DejaVu Sans"
rcParams["axes.unicode_minus"] = False
GREEN, RUST, TEAL, INK, MUTED = "#1B4332", "#B34A32", "#4A7C7E", "#16181D", "#6B6B6B"
OUT = "figures/deck"
os.makedirs(OUT, exist_ok=True)
SR = 16000


def f0(path):
    x, _ = decode(path, SR)
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=SR)
    return call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]


def clean(f):
    """Drop octave spikes: keep 100-450 Hz, replace the rest with NaN."""
    g = f.copy()
    g[(g < 100) | (g > 450)] = np.nan
    return g


def fig_pitch():
    s = clean(f0("audio/clips/S_59_73.wav"))
    b = clean(f0("audio/clips/B_58_72.wav"))
    y = clean(f0("audio/clips/Y_59_73.wav"))
    n = min(len(s), len(b), len(y))
    t = np.arange(n) * 0.01
    fig, ax = plt.subplots(figsize=(9.6, 3.6), dpi=220)
    fig.patch.set_alpha(0); ax.set_facecolor("none")
    ax.plot(t, s[:n], lw=1.5, color=GREEN, label="S  Jay Chou, album vocal")
    ax.plot(t - 0.5, b[:n] / (2 ** (210 / 1200)), lw=1.3, color=RUST, alpha=0.95,
            label="B  AI Stefanie Sun (shifted -2.1 st for display)")
    ax.plot(t, y[:n], lw=1.1, color=TEAL, alpha=0.95, ls=(0, (4, 2)), label="Y  our So-VITS model")
    for sec, name in [(1.26, "Wo zhi qu yi piao ai liao jie"), (5.58, "Zhi lian ni hua shen de die"), (11.14, "Ni fa ru xue")]:
        ax.axvline(sec, color=MUTED, lw=0.6, ls=(0, (3, 4)), alpha=0.7)
        ax.text(sec + 0.12, 128, name, fontsize=6.4, color=MUTED, rotation=0)
    ax.set_ylim(100, 450); ax.set_xlim(0, 14)
    ax.set_xlabel("Time on S excerpt (s)", fontsize=9, color=MUTED)
    ax.set_ylabel("F0 (Hz)", fontsize=9, color=MUTED)
    ax.legend(frameon=False, fontsize=7.4, loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=7.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_pitch.png"), transparent=True)
    print("fig_pitch.png")


def fig_transposition():
    rows = json.load(open("results/timeline_map.json"))
    good = [d for d in rows if d["r"] >= 0.6 and abs(d["cents"]) < 500]
    x = np.array([d["b_start"] for d in good]); y = np.array([d["cents"] for d in good])
    fig, ax = plt.subplots(figsize=(7.4, 3.6), dpi=220)
    fig.patch.set_alpha(0); ax.set_facecolor("none")
    ax.axhspan(y.mean() - y.std(), y.mean() + y.std(), color=RUST, alpha=0.13, lw=0)
    ax.axhline(y.mean(), color=RUST, lw=1.3)
    ax.scatter(x, y, s=52, color=GREEN, zorder=3, edgecolor="white", linewidth=0.6)
    ax.set_xlabel("Time in B (s)", fontsize=9, color=MUTED)
    ax.set_ylabel("Pitch offset vs original (cents)", fontsize=9, color=MUTED)
    ax.set_title("Constant pitch shift: %+.0f ± %.0f cents across %d windows" % (y.mean(), y.std(), len(y)),
                 fontsize=10, color=INK, loc="left", pad=10)
    ax.set_ylim(0, 300); ax.set_xlim(0, 130)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=7.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_transposition.png"), transparent=True)
    print("fig_transposition.png")


def fig_coverage():
    reference = []
    for fn in sorted(os.listdir("voice/raw")):
        if fn.endswith(".m4a"):
            reference.append(f0("voice/raw/" + fn))
    reference = np.concatenate(reference)
    y = f0("audio/clips/Y_59_73.wav")
    reference = reference[(reference > 60) & (reference < 420)]; y = y[(y > 60) & (y < 420)]
    fig, ax = plt.subplots(figsize=(7.4, 3.6), dpi=220)
    fig.patch.set_alpha(0); ax.set_facecolor("none")
    bins = np.arange(60, 420, 8)
    ax.hist(reference, bins=bins, density=True, color=GREEN, alpha=0.55, label="Speaker reference (10 takes)")
    ax.hist(y, bins=bins, density=True, color=RUST, alpha=0.55, label="Y, original key")
    ax.axvline(np.percentile(reference, 99), color=GREEN, ls="--", lw=1.0)
    ax.text(np.percentile(reference, 99) - 6, ax.get_ylim()[1] * 0.9, "reference p99 = %.0f Hz" % np.percentile(reference, 99),
            fontsize=7.4, color=GREEN, ha="right")
    ax.axvline(np.median(y), color=RUST, ls="--", lw=1.0)
    ax.text(np.median(y) + 4, ax.get_ylim()[1] * 0.75, "Y median = %.0f Hz" % np.median(y),
            fontsize=7.4, color=RUST)
    ax.set_xlabel("Fundamental frequency (Hz)", fontsize=9, color=MUTED)
    ax.set_ylabel("Density", fontsize=9, color=MUTED)
    ax.set_title("Y sits above most reference pitches", fontsize=10, color=INK, loc="left", pad=10)
    ax.legend(frameon=False, fontsize=7.6, loc="upper right")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=7.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_coverage.png"), transparent=True)
    print("fig_coverage.png")


if __name__ == "__main__":
    fig_pitch(); fig_transposition(); fig_coverage()
