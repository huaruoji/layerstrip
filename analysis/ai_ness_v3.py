"""AI-ness v3: localized voicing failures (#4) and vowel-resonance medians (#5)."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_io import decode
import parselmouth
from parselmouth.praat import call

SR = 16000

FILES = {
    "B_ai":       "work/stems/htdemucs/b_ai_sunyanzi/vocals.wav",
    "SY_yujian":  "work/stems/htdemucs/SY_yujian/vocals.wav",
    "SY_tianhei": "work/stems/htdemucs/SY_tianhei/vocals.wav",
    "Y_lead":     "audio/clips/Y_59_73.wav",
    "LEAD_2246":  "voice/raw/2026-12-01_2246.m4a",
    "LEAD_2237":  "voice/raw/2026-12-01_2237.m4a",
}


def analyse(path, max_s=70.0):
    x, _ = decode(path, SR)
    x = x[: int(max_s * SR)]
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=SR)
    pitch = call(snd, "To Pitch (ac)", 0.005, 75, 15, "no", 0.03, 0.45, 0.01, 0.35, 0.14, 800)
    f0 = pitch.selected_array["frequency"]
    v = f0 > 0
    step = 0.005

    # short dropouts: 15-60 ms unvoiced inside otherwise continuous voicing
    drops = 0
    i = 0
    n = len(v)
    while i < n:
        if not v[i]:
            j = i
            while j < n and not v[j]:
                j += 1
            dur = (j - i) * step
            before = v[max(0, i - 20):i].sum() if i >= 20 else 0
            after = v[j:j + 20].sum()
            if 0.015 <= dur <= 0.06 and before >= 15 and after >= 15:
                drops += 1
            i = j
        else:
            i += 1

    # near-octave excursions between consecutive voiced frames
    cents = 1200 * np.log2(np.where(v, f0, np.nan))
    d = np.abs(np.diff(cents))
    jumps = int(np.nansum(d > 600))
    voiced_s = float(v.sum() * step)

    # formants on voiced frames
    fm = call(snd, "To Formant (burg)", 0.005, 5, 5500, 0.025, 50)
    xs = fm.xs()
    m = min(len(xs), len(v))
    idx = np.flatnonzero(v[:m])[::4]
    f1 = np.array([fm.get_value_at_time(1, xs[i]) for i in idx])
    f2 = np.array([fm.get_value_at_time(2, xs[i]) for i in idx])
    ok = np.isfinite(f1) & np.isfinite(f2) & (f1 > 200) & (f1 < 1000) & (f2 > 800) & (f2 < 3000)
    voiced_sampled = max(1, len(idx))
    return {
        "voiced_seconds": round(voiced_s, 1),
        "short_dropouts": drops,
        "dropouts_per_s": round(drops / voiced_s, 3) if voiced_s else None,
        "octave_jumps": jumps,
        "jumps_per_s": round(jumps / voiced_s, 3) if voiced_s else None,
        "formant_frames": int(ok.sum()),
        "formant_valid_frac": round(float(ok.sum() / voiced_sampled), 3),
        "f1_median": round(float(np.median(f1[ok])), 1) if ok.any() else None,
        "f2_median": round(float(np.median(f2[ok])), 1) if ok.any() else None,
    }


def main():
    out = {}
    for name, path in FILES.items():
        if not os.path.exists(path):
            continue
        out[name] = analyse(path)
        print("%-11s %s" % (name, json.dumps(out[name])))
    os.makedirs("results", exist_ok=True)
    json.dump(out, open("results/ai_ness_v3.json", "w"), indent=1)
    print("wrote results/ai_ness_v3.json")


if __name__ == "__main__":
    main()
