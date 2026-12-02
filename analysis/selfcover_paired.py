"""Rigorous matched-content comparison on the self-cover, with paired statistics."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_io import decode
import parselmouth, librosa
from parselmouth.praat import call
from scipy.fft import dct
from scipy.signal import periodogram, butter, sosfiltfilt
from scipy.stats import wilcoxon

SR = 16000
REAL = "work/stems/htdemucs/SY_yujian/vocals.wav"
AI = "work/stems/htdemucs/ai_sy_yujian/vocals.wav"
OFFSET = -5.0


def metrics(path, start, dur=10.0):
    x, _ = decode(path, SR)
    seg = x[int(start * SR): int((start + dur) * SR)]
    if len(seg) < dur * SR * 0.9:
        return None
    snd = parselmouth.Sound(seg.astype("float64"), sampling_frequency=SR)
    f = call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]
    hnr = call(snd, "To Harmonicity (cc)", 0.01, 75, 0.1, 1.0).values[0]
    v = f > 0
    n = min(len(v), len(hnr))
    v, hnr = v[:n], hnr[:n]
    if v.mean() < 0.35:
        return None

    S = np.abs(librosa.stft(seg, n_fft=2048, hop_length=160))
    m = min(S.shape[1], len(v))
    S, vv = S[:, :m], v[:m]
    fr = librosa.fft_frequencies(sr=SR, n_fft=2048)
    keep = (fr >= 80) & (fr <= 7600)
    hi = (fr >= 4000) & (fr <= 8000)
    hi_ratio = float(S[hi][:, vv].sum() / (S[keep][:, vv].sum() + 1e-9))

    mel = librosa.feature.melspectrogram(y=seg, sr=SR, n_fft=512, hop_length=160, n_mels=32, fmin=300, fmax=4000)
    md = librosa.power_to_db(mel + 1e-10)

    runs, st = [], None
    for i, flag in enumerate(v):
        if flag and st is None:
            st = i
        elif not flag and st is not None:
            if i - st >= 30:
                runs.append((st, i))
            st = None

    powers, rates, depths, jitter, glide = [], [], [], [], []
    logf = np.log2(np.where(v, f, np.nan))
    for a, b in runs:
        s2 = md[:, a:b]
        if s2.shape[1] >= 30:
            for row in dct(s2, axis=0, norm="ortho")[1:7]:
                d = row - np.linspace(row[0], row[-1], len(row))
                if len(d) >= 32:
                    fr2, pw = periodogram(d, fs=100.0, window="hann")
                    band = (fr2 >= 10) & (fr2 <= 30)
                    if band.any():
                        powers.append(float(pw[band].sum()))
        seg_log = logf[a:b]
        if len(seg_log) >= 40 and not np.isnan(seg_log).any():
            k = 25
            trend = np.array([np.median(seg_log[max(0, i - k):i + k + 1]) for i in range(len(seg_log))])
            d = (seg_log - trend) * 1200.0
            depths.append(float(np.std(d)))
            if len(d) > 60:
                ac = np.correlate(d, d, mode="full")[len(d) - 1:]
                ac = ac / (ac[0] + 1e-9)
                lo, hi2 = 11, 26
                if hi2 < len(ac):
                    lag = lo + int(np.argmax(ac[lo:hi2]))
                    rates.append(100.0 / lag)
            jitter.append(float(np.mean(np.abs(np.diff(seg_log))) * 1200))
            glide.append(float(np.mean(np.abs(np.diff(seg_log, 2))) * 1200))

    # breath level
    sos = butter(4, [700, 5000], btype="band", fs=SR, output="sos")
    xb = sosfiltfilt(sos, seg)
    rel = []
    run = 0
    for i in range(1, len(v)):
        if not v[i]:
            run += 1
        else:
            if run * 0.01 >= 0.12 and i - run > 10 and i + 10 < len(v):
                ga, gb = int((i - run) * 160), int(i * 160)
                near = np.concatenate([seg[max(0, ga - SR // 2):ga], seg[gb:gb + SR // 2]])
                if len(near) > 1600 and gb > ga:
                    vr = np.sqrt(np.mean(near ** 2)) + 1e-9
                    gr = np.sqrt(np.mean(xb[ga:gb] ** 2)) + 1e-9
                    rel.append(20 * np.log10(gr / vr))
            run = 0

    return {
        "hnr": float(np.nanmedian(hnr[v])),
        "hi4_8k": hi_ratio,
        "env_motion": float(np.median(powers)) if powers else None,
        "vibrato_rate": float(np.median(rates)) if rates else None,
        "vibrato_depth": float(np.median(depths)) if depths else None,
        "jitter": float(np.median(jitter)) if jitter else None,
        "glide": float(np.median(glide)) if glide else None,
        "breath_db": float(np.median(rel)) if rel else None,
    }


def main():
    rows = []
    for rs in range(20, 195, 10):
        a = metrics(REAL, rs)
        b = metrics(AI, rs + OFFSET)
        if a and b:
            rows.append({"start": rs, "real": a, "ai": b})
    print("usable windows:", len(rows))
    keys = ["hnr", "hi4_8k", "env_motion", "vibrato_rate", "vibrato_depth", "jitter", "glide", "breath_db"]
    out = {}
    print("%-14s %10s %10s %9s %8s" % ("metric", "real med", "ai med", "delta%", "p"))
    for k in keys:
        a = np.array([r["real"][k] for r in rows if r["real"][k] is not None and r["ai"][k] is not None])
        b = np.array([r["ai"][k] for r in rows if r["real"][k] is not None and r["ai"][k] is not None])
        if len(a) < 5:
            continue
        d = 100 * (b - a) / np.abs(a)
        try:
            p = float(wilcoxon(a, b).pvalue)
        except Exception:
            p = float("nan")
        out[k] = {"n": int(len(a)), "real_median": float(np.median(a)), "ai_median": float(np.median(b)),
                  "median_delta_pct": float(np.median(d)), "p_wilcoxon": p}
        print("%-14s %10.4f %10.4f %+8.1f%% %8.4f" % (k, np.median(a), np.median(b), np.median(d), p))
    json.dump(out, open("results/selfcover_paired.json", "w"), indent=1)
    print("wrote results/selfcover_paired.json")


if __name__ == "__main__":
    main()
