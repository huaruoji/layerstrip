"""Speaker-level descriptors of 'AI-ness': converted vs real voice."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_io import decode
import parselmouth
from parselmouth.praat import call

SR = 16000
STEP = 0.01

FILES = {
    "B_ai":        "work/stems/htdemucs/b_ai_sunyanzi/vocals.wav",
    "SY_yujian":   "work/stems/htdemucs/SY_yujian/vocals.wav",
    "SY_tianhei":  "work/stems/htdemucs/SY_tianhei/vocals.wav",
    "Y_lead":      "audio/clips/Y_59_73.wav",
    "LEAD_2246":   "voice/raw/2026-12-01_2246.m4a",
    "LEAD_2237":   "voice/raw/2026-12-01_2237.m4a",
    "LEAD_2324":   "voice/raw/2026-11-25_2324.m4a",
}


def analyse(path, max_s=70.0):
    x, _ = decode(path, SR)
    x = x[: int(max_s * SR)]
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=SR)
    pitch = call(snd, "To Pitch", STEP, 75, 600)
    f0 = pitch.selected_array["frequency"]
    hnr = call(snd, "To Harmonicity (cc)", 0.01, 75, 0.1, 1.0).values[0]
    v = f0 > 0
    n = min(len(v), len(hnr))
    v, hnr = v[:n], hnr[:n]
    logf = np.log2(np.where(v, f0[:n], np.nan))

    # vibrato: within voiced runs >= 0.5 s
    runs, start = [], None
    for i, flag in enumerate(v):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            if i - start >= 50:
                runs.append((start, i))
            start = None
    if start is not None and len(v) - start >= 50:
        runs.append((start, len(v)))

    rates, depths = [], []
    jitter, glide = [], []
    for a, b in runs[:80]:
        seg = logf[a:b]
        if np.isnan(seg).any():
            continue
        # detrend with a 250 ms median filter
        k = 25
        trend = np.array([np.median(seg[max(0, i - k):i + k + 1]) for i in range(len(seg))])
        d = (seg - trend) * 1200.0  # cents
        depth = float(np.std(d))
        depths.append(depth)
        if len(d) > 60:
            ac = np.correlate(d, d, mode="full")[len(d) - 1:]
            ac = ac / (ac[0] + 1e-9)
            lo, hi = 11, 26  # 3.8-9.1 Hz at 100 fps
            if hi < len(ac):
                lag = lo + int(np.argmax(ac[lo:hi]))
                rates.append(100.0 / lag)
        jitter.append(float(np.mean(np.abs(np.diff(seg))) * 1200))
        glide.append(float(np.mean(np.abs(np.diff(seg, 2))) * 1200))

    # spectral descriptors on voiced frames
    import librosa
    S = np.abs(librosa.stft(x, n_fft=2048, hop_length=160))
    m = min(S.shape[1], len(v))
    S, vv = S[:, :m], v[:m]
    freqs = librosa.fft_frequencies(sr=SR, n_fft=2048)
    keep = (freqs >= 80) & (freqs <= 7600)
    ltas = S[keep][:, vv].mean(axis=1)
    ltas_db = 20 * np.log10(ltas + 1e-9)
    octv = np.log2(freqs[keep] / 80.0)
    tilt = float(np.polyfit(octv, ltas_db, 1)[0])  # dB per octave
    hi = (freqs >= 4000) & (freqs <= 8000)
    band_hi = float(S[hi][:, vv].sum() / (S[keep][:, vv].sum() + 1e-9))
    flat = float(librosa.feature.spectral_flatness(S=S[:, vv])[0].mean())

    # dynamics: rms variation inside voiced frames
    rms = librosa.feature.rms(y=x, frame_length=400, hop_length=160)[0][:m]
    dyn = float(np.std(20 * np.log10(rms[vv] + 1e-9)))

    # breath gaps: unvoiced runs >= 120 ms
    gaps = []
    run = 0
    for i in range(1, len(v)):
        if not v[i]:
            run += 1
        else:
            if run * STEP >= 0.12:
                gaps.append((i - run, i))
            run = 0
    gap_energy = []
    for a, b in gaps:
        if b > a:
            seg = x[int(a * STEP * SR): int(b * STEP * SR)]
            if len(seg) > 32:
                gap_energy.append(float(np.sqrt((seg ** 2).mean())))

    voiced_rms = float(np.sqrt((x[: int(m * 160 / SR * SR)] ** 2).mean()))
    return {
        "median_f0": float(np.median(f0[v])) if v.any() else None,
        "voiced_ratio": float(v.mean()),
        "hnr_db": float(np.nanmedian(hnr[v])),
        "tilt_db_per_oct": tilt,
        "hi_4_8k_ratio": band_hi,
        "flatness": flat,
        "vibrato_rate_hz": float(np.median(rates)) if rates else None,
        "vibrato_rate_iqr": float(np.percentile(rates, 75) - np.percentile(rates, 25)) if rates else None,
        "vibrato_depth_cents": float(np.median(depths)) if depths else None,
        "jitter_cents": float(np.median(jitter)) if jitter else None,
        "glide_cents": float(np.median(glide)) if glide else None,
        "dyn_db": dyn,
        "n_breaths": len(gap_energy),
        "breath_rms": float(np.median(gap_energy)) if gap_energy else None,
    }


def main():
    out = {}
    for name, path in FILES.items():
        if not os.path.exists(path):
            print("missing", name); continue
        out[name] = analyse(path)
        print(name, json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in out[name].items()}))
    os.makedirs("results", exist_ok=True)
    json.dump(out, open("results/ai_ness.json", "w"), indent=1)
    print("\nwrote results/ai_ness.json")


if __name__ == "__main__":
    main()
