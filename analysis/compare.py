"""Compare two takes: onset alignment, F0 correlation, one figure."""
import argparse, json, os
import numpy as np


def f0_contour(path, sr=16000, floor=75, ceiling=600, step=0.01, window=None):
    import parselmouth
    from parselmouth.praat import call
    from audio_io import decode, decode_window
    if window:
        y, _ = decode_window(path, window[0], window[1], sr)
    else:
        y, _ = decode(path, sr)
    snd = parselmouth.Sound(y.astype("float64"), sampling_frequency=sr)
    p = call(snd, "To Pitch", step, floor, ceiling)
    return p.selected_array["frequency"]


def normalise_octaves(f0, target=200.0):
    v = f0[f0 > 0]
    if v.size == 0:
        return f0
    med = float(np.median(v))
    return f0 * (2.0 ** -np.round(np.log2(med / target)))


def alignment(path_a, path_b):
    import librosa
    from audio_io import decode
    ya, sr = decode(path_a, 16000)
    yb, _ = decode(path_b, 16000)
    ea = librosa.onset.onset_strength(y=ya, sr=sr)
    eb = librosa.onset.onset_strength(y=yb, sr=sr)
    n = min(len(ea), len(eb))
    ea, eb = ea[:n] - ea[:n].mean(), eb[:n] - eb[:n].mean()
    c = np.correlate(ea, eb, mode="full")
    lag = int(np.argmax(c) - (len(eb) - 1))
    denom = np.linalg.norm(ea) * np.linalg.norm(eb) + 1e-9
    return {"lag_frames": lag,
            "lag_ms": round(lag * 512 / sr * 1000, 1),
            "onset_env_corr": round(float(np.max(c) / denom), 4)}


def f0_stats(path_a, path_b):
    fa, fb = f0_contour(path_a), f0_contour(path_b)
    n = min(len(fa), len(fb))
    both = (fa[:n] > 0) & (fb[:n] > 0)
    if both.sum() < 10:
        return {"n": int(both.sum()), "r_raw": None, "r_octave_normalised": None}
    r_raw = float(np.corrcoef(fa[:n][both], fb[:n][both])[0, 1])
    na, nb = normalise_octaves(fa[:n]), normalise_octaves(fb[:n])
    r_norm = float(np.corrcoef(na[both], nb[both])[0, 1])
    return {"n": int(both.sum()),
            "r_raw": round(r_raw, 4),
            "r_octave_normalised": round(r_norm, 4),
            "median_a_hz": round(float(np.median(fa[fa > 0])), 1),
            "median_b_hz": round(float(np.median(fb[fb > 0])), 1)}


def plot(path_a, path_b, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fa, fb = normalise_octaves(f0_contour(path_a)), normalise_octaves(f0_contour(path_b))
    n = min(len(fa), len(fb))
    t = np.arange(n) * 0.01
    fig, ax = plt.subplots(figsize=(10, 3.2), dpi=160)
    ax.plot(t, np.where(fa[:n] > 0, fa[:n], np.nan), lw=1.0, label=os.path.basename(path_a))
    ax.plot(t, np.where(fb[:n] > 0, fb[:n], np.nan), lw=1.0, label=os.path.basename(path_b))
    ax.set_xlabel("time (s)")
    ax.set_ylabel("F0 (Hz, octave-normalised)")
    ax.legend(frameon=False, fontsize=8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    fig.tight_layout()
    fig.savefig(out)
    print("wrote", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--out", default="figures/compare.png")
    a = ap.parse_args()
    print(json.dumps({"a": a.a, "b": a.b, "alignment": alignment(a.a, a.b),
                      "f0": f0_stats(a.a, a.b)}, indent=2))
    plot(a.a, a.b, a.out)


if __name__ == "__main__":
    main()
