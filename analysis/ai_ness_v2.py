"""AI-ness v2: envelope-motion and breath metrics following the external review.

Descriptive only. Without a self-conversion control, none of these numbers may be
attributed to the model.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_io import decode
import parselmouth
from parselmouth.praat import call
import librosa
from scipy.fft import dct
from scipy.signal import periodogram, butter, sosfiltfilt

SR = 16000
HOP = 160  # 10 ms

FILES = {
    "B_ai":       "work/stems/htdemucs/b_ai_sunyanzi/vocals.wav",
    "SY_yujian":  "work/stems/htdemucs/SY_yujian/vocals.wav",
    "SY_tianhei": "work/stems/htdemucs/SY_tianhei/vocals.wav",
    "Y_lead":     "audio/clips/Y_59_73.wav",
    "LEAD_2246":  "voice/raw/2026-12-01_2246.m4a",
    "LEAD_2237":  "voice/raw/2026-12-01_2237.m4a",
    "LEAD_2324":  "voice/raw/2026-11-25_2324.m4a",
}


def voicing(x):
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=SR)
    f0 = call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]
    return f0, f0 > 0


def runs_of(mask, min_frames):
    out, start = [], None
    for i, f in enumerate(mask):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start >= min_frames:
                out.append((start, i))
            start = None
    if start is not None and len(mask) - start >= min_frames:
        out.append((start, len(mask)))
    return out


def envelope_motion(mel_db, runs):
    """Median 10-30 Hz modulation power of DCT coefficients 1-6 inside sustained vowels."""
    powers = []
    for a, b in runs:
        seg = mel_db[:, a:b]
        if seg.shape[1] < 30:
            continue
        c = dct(seg, axis=0, norm="ortho")[1:7]
        for row in c:
            d = row - np.linspace(row[0], row[-1], len(row))
            if len(d) < 32:
                continue
            f, p = periodogram(d, fs=100.0, window="hann")
            band = (f >= 10) & (f <= 30)
            if band.any():
                powers.append(float(p[band].sum()))
    return float(np.median(powers)) if powers else None


def edge_sharpness(mel_db, runs):
    """Peak L1 change between adjacent mel frames within +-40 ms of a voiced-run onset."""
    mel = mel_db - mel_db.max(axis=0, keepdims=True)
    p = np.exp(mel / 3.0)
    p = p / (p.sum(axis=0, keepdims=True) + 1e-9)
    peaks = []
    for a, _ in runs:
        lo, hi = max(1, a - 4), min(p.shape[1] - 1, a + 4)
        d = [float(np.abs(p[:, i] - p[:, i - 1]).sum()) for i in range(lo, hi + 1)]
        if d:
            peaks.append(max(d))
    return float(np.median(peaks)) if peaks else None


def breath_level(x, v):
    """Breath RMS relative to neighbouring voiced RMS, in dB (level-matched within file)."""
    sos = butter(4, [700, 5000], btype="band", fs=SR, output="sos")
    xb = sosfiltfilt(sos, x)
    frame = 160
    rel, silent, total = [], 0, 0
    for a, b in runs_of(~v, 12):  # >=120 ms unvoiced
        ga = int(a * frame); gb = int(b * frame)
        if gb - ga < 160:
            continue
        near = np.concatenate([x[max(0, ga - SR // 2):ga], x[gb:gb + SR // 2]])
        if len(near) < 1600:
            continue
        v_rms = np.sqrt(np.mean(near ** 2)) + 1e-9
        g_rms = np.sqrt(np.mean(xb[ga:gb] ** 2)) + 1e-9
        db = 20 * np.log10(g_rms / v_rms)
        rel.append(db)
        total += 1
        if db < -45:
            silent += 1
    return {
        "n_gaps": total,
        "breath_rel_db_median": float(np.median(rel)) if rel else None,
        "silent_gap_frac": (silent / total) if total else None,
    }


def analyse(path, max_s=70.0):
    x, _ = decode(path, SR)
    x = x[: int(max_s * SR)]
    f0, v = voicing(x)
    mel = librosa.feature.melspectrogram(y=x, sr=SR, n_fft=512, hop_length=HOP,
                                         n_mels=32, fmin=300, fmax=4000)
    mel_db = librosa.power_to_db(mel + 1e-10)
    n = min(mel_db.shape[1], len(v))
    mel_db, v = mel_db[:, :n], v[:n]
    sustained = runs_of(v, 30)      # >= 300 ms
    onsets = runs_of(v, 8)          # >= 80 ms
    out = {
        "envelope_motion_power": envelope_motion(mel_db, sustained),
        "edge_sharpness_l1": edge_sharpness(mel_db, onsets),
        "n_sustained_runs": len(sustained),
    }
    out.update(breath_level(x, v))
    return out


def main():
    out = {}
    for name, path in FILES.items():
        if not os.path.exists(path):
            print("missing", name)
            continue
        out[name] = analyse(path)
        print("%-11s %s" % (name, json.dumps({k: (round(v, 4) if isinstance(v, float) else v)
                                              for k, v in out[name].items()})))
    os.makedirs("results", exist_ok=True)
    json.dump(out, open("results/ai_ness_v2.json", "w"), indent=1)
    print("wrote results/ai_ness_v2.json")


if __name__ == "__main__":
    main()
