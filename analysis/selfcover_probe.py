"""Does the AI self-cover of Yu Jian reuse Sun Yanzi's own performance?"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_io import decode
import parselmouth
from parselmouth.praat import call
import librosa

SR = 16000
REAL = "work/stems/htdemucs/SY_yujian/vocals.wav"
AI = "work/stems/htdemucs/ai_sy_yujian/vocals.wav"


def f0(path):
    x, _ = decode(path, SR)
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=SR)
    return call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]


def f0_scan(a_path, b_path, win=12.0, step=2.0):
    """Slide the most-voiced window of A across B, return best offset and r."""
    fa_all = f0(a_path)
    L = int(win * 100)
    best_start, best_voiced = 0, -1
    for s in range(0, max(1, len(fa_all) - L), 100):
        v = float((fa_all[s:s + L] > 0).mean())
        if v > best_voiced:
            best_voiced, best_start = v, s
    fa = fa_all[best_start:best_start + L]
    print("source window: %.1fs (voiced %.0f%%)" % (best_start / 100.0, 100 * best_voiced))
    xb, _ = decode(b_path, SR)
    best = (-9, None)
    for start in np.arange(0, max(0.0, len(xb) / SR - win), step):
        seg = xb[int(start * SR): int((start + win) * SR)]
        snd = parselmouth.Sound(seg.astype("float64"), sampling_frequency=SR)
        fb = call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]
        n = min(len(fa), len(fb))
        m = (fa[:n] > 0) & (fb[:n] > 0)
        if m.sum() < 300:
            continue
        r = float(np.corrcoef(fa[:n][m], fb[:n][m])[0, 1])
        if r > best[0]:
            best = (r, float(start))
    return best


def descriptors(path, start, dur):
    x, _ = decode(path, SR)
    seg = x[int(start * SR): int((start + dur) * SR)]
    snd = parselmouth.Sound(seg.astype("float64"), sampling_frequency=SR)
    p = call(snd, "To Pitch", 0.01, 75, 600)
    f = p.selected_array["frequency"]
    hnr = call(snd, "To Harmonicity (cc)", 0.01, 75, 0.1, 1.0).values[0]
    v = f > 0
    n = min(len(v), len(hnr))
    v, hnr = v[:n], hnr[:n]
    S = np.abs(librosa.stft(seg, n_fft=2048, hop_length=160))
    m = min(S.shape[1], len(v))
    S, vv = S[:, :m], v[:m]
    fr = librosa.fft_frequencies(sr=SR, n_fft=2048)
    keep = (fr >= 80) & (fr <= 7600)
    hi = (fr >= 4000) & (fr <= 8000)
    band_hi = float(S[hi][:, vv].sum() / (S[keep][:, vv].sum() + 1e-9))
    mel = librosa.feature.melspectrogram(y=seg, sr=SR, n_fft=512, hop_length=160, n_mels=32, fmin=300, fmax=4000)
    mel_db = librosa.power_to_db(mel + 1e-10)
    from scipy.fft import dct
    from scipy.signal import periodogram
    runs, st = [], None
    for i, flag in enumerate(v):
        if flag and st is None:
            st = i
        elif not flag and st is not None:
            if i - st >= 30:
                runs.append((st, i))
            st = None
    powers = []
    mm = min(mel_db.shape[1], len(v))
    for a, b in runs:
        seg2 = mel_db[:, a:b]
        if seg2.shape[1] < 30:
            continue
        c = dct(seg2, axis=0, norm="ortho")[1:7]
        for row in c:
            d = row - np.linspace(row[0], row[-1], len(row))
            if len(d) < 32:
                continue
            fr2, pw = periodogram(d, fs=100.0, window="hann")
            band = (fr2 >= 10) & (fr2 <= 30)
            if band.any():
                powers.append(float(pw[band].sum()))
    drops = 0
    run = 0
    for i in range(1, len(v)):
        if not v[i]:
            run += 1
        else:
            if 3 <= run <= 12 and i - run > 20 and i + 20 < len(v) and v[i - run - 15:i - run].sum() >= 12 and v[i:i + 15].sum() >= 12:
                drops += 1
            run = 0
    return {
        "median_f0": float(np.median(f[v])) if v.any() else None,
        "voiced_ratio": float(v.mean()),
        "hnr_db": float(np.nanmedian(hnr[v])),
        "hi_4_8k_ratio": band_hi,
        "envelope_motion": float(np.median(powers)) if powers else None,
        "dropouts_per_s": round(drops / max(1e-9, v.sum() * 0.01), 3),
    }


if __name__ == "__main__":
    print("real dur %.1fs | ai dur %.1fs" % (
        len(decode(REAL, SR)[0]) / SR, len(decode(AI, SR)[0]) / SR))
    r, off = f0_scan(REAL, AI, win=12.0, step=0.5)
    print("best F0 match: r=%.3f at AI %.1fs" % (r, off))
    src_start = 145.0
    d_real = descriptors(REAL, src_start, 30.0)
    d_ai = descriptors(AI, off, 30.0)
    print("real:", json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in d_real.items()}))
    print("ai  :", json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in d_ai.items()}))
    os.makedirs("results", exist_ok=True)
    json.dump({"offset_s": off, "f0_r": r, "real": d_real, "ai": d_ai},
              open("results/selfcover_yujian.json", "w"), indent=1)
    print("wrote results/selfcover_yujian.json")
