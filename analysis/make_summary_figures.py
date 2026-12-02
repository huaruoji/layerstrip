"""Two figures: transposition consistency and pitch-range coverage."""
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

rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "DejaVu Sans"]
rcParams["axes.unicode_minus"] = False
INK, ACCENT, MUTED, PAPER = "#16181D", "#A03A2A", "#6B6B6B", "#FBFAF7"
SR = 16000


def f0_of(path):
    x, _ = decode(path, SR)
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=SR)
    f = call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]
    return f[f > 0]


def transposition_figure():
    rows = json.load(open("results/timeline_map.json"))
    good = [d for d in rows if d["r"] >= 0.6 and abs(d["cents"]) < 500]
    x = np.array([d["b_start"] for d in good])
    y = np.array([d["cents"] for d in good])
    fig, ax = plt.subplots(figsize=(9.2, 3.4), dpi=200)
    fig.patch.set_facecolor(PAPER); ax.set_facecolor(PAPER)
    ax.axhspan(y.mean() - y.std(), y.mean() + y.std(), color=ACCENT, alpha=0.10, lw=0)
    ax.axhline(y.mean(), color=ACCENT, lw=1.2)
    ax.scatter(x, y, s=42, color=INK, zorder=3)
    ax.set_xlabel("B 的时间（秒）", fontsize=10, color=MUTED)
    ax.set_ylabel("相对原唱的音高差（音分）", fontsize=10, color=MUTED)
    ax.set_title("移调是固定参数：%d 个窗口，%.0f ± %.0f 音分" % (len(y), y.mean(), y.std()),
                 fontsize=11, color=INK, loc="left")
    ax.set_ylim(0, 300); ax.set_xlim(0, 130)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=9)
    fig.tight_layout(); fig.savefig("figures/transposition_consistency.png", facecolor=PAPER)
    print("wrote figures/transposition_consistency.png", len(y), "points")


def coverage_figure():
    train = []
    for fn in sorted(os.listdir("voice/raw")):
        if fn.endswith(".m4a"):
            train.append(f0_of("voice/raw/" + fn))
    train = np.concatenate(train)
    s = f0_of("audio/clips/S_59_73.wav")
    y = f0_of("audio/clips/Y_59_73.wav")
    fig, ax = plt.subplots(figsize=(9.2, 3.4), dpi=200)
    fig.patch.set_facecolor(PAPER); ax.set_facecolor(PAPER)
    bins = np.arange(60, 420, 8)
    ax.hist(train, bins=bins, color=MUTED, alpha=0.55, label="训练数据（10 条录音）")
    ax.hist(y, bins=bins, color=ACCENT, alpha=0.55, label="Y 的输出")
    ax.axvline(np.percentile(train, 99), color=MUTED, ls="--", lw=1)
    ax.text(np.percentile(train, 99) + 4, ax.get_ylim()[1] * 0.85, "训练 p99 = %.0f Hz" % np.percentile(train, 99),
            fontsize=9, color=MUTED)
    ax.set_xlabel("基频 F0（Hz）", fontsize=10, color=MUTED)
    ax.set_ylabel("帧数", fontsize=10, color=MUTED)
    ax.set_title("输出落在训练音域之外：训练中位 %.0f Hz，Y 中位 %.0f Hz" % (np.median(train), np.median(y)),
                 fontsize=11, color=INK, loc="left")
    ax.legend(frameon=False, fontsize=9)
    for s2 in ("top", "right"):
        ax.spines[s2].set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=9)
    fig.tight_layout(); fig.savefig("figures/pitch_coverage.png", facecolor=PAPER)
    print("wrote figures/pitch_coverage.png", "train p50 %.0f p99 %.0f | Y p50 %.0f" % (
        np.median(train), np.percentile(train, 99), np.median(y)))


if __name__ == "__main__":
    transposition_figure()
    coverage_figure()
