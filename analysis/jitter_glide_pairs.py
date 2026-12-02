"""Two checks: (a) chroma key-shift between B and S, (b) jitter/glide on the cross-singer pairs."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_io import decode
import librosa, parselmouth
from parselmouth.praat import call
from scipy.stats import wilcoxon

SR = 16000


def chroma(path, start, dur=30.0):
    x, _ = decode(path, SR)
    seg = x[int(start * SR): int((start + dur) * SR)]
    c = librosa.feature.chroma_cens(y=seg, sr=SR)
    return c.mean(axis=1)


def key_shift():
    # B 58-88 s vs S 59-89 s (aligned window)
    cb = chroma("work/stems/htdemucs/b_ai_sunyanzi/vocals.wav", 58.0)
    cs = chroma("work/stems/htdemucs/s_source/vocals.wav", 59.0)
    best = (-9, None)
    for k in range(12):
        r = float(np.corrcoef(np.roll(cb, k), cs)[0, 1])
        if r > best[0]:
            best = (r, k)
    print("chroma best rotation: %d semitones (r=%.3f)" % (best[1], best[0]))
    return {"rotation_semitones": best[1], "r": best[0]}


def f0(path):
    x, _ = decode(path, SR)
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=SR)
    return call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]


def jitter_glide(path, start, dur=10.0):
    x, _ = decode(path, SR)
    seg = x[int(start * SR): int((start + dur) * SR)]
    snd = parselmouth.Sound(seg.astype("float64"), sampling_frequency=SR)
    f = call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]
    v = f > 0
    logf = np.log2(np.where(v, f, np.nan))
    runs, st = [], None
    for i, flag in enumerate(v):
        if flag and st is None:
            st = i
        elif not flag and st is not None:
            if i - st >= 40:
                runs.append((st, i))
            st = None
    j, g = [], []
    for a, b in runs:
        s = logf[a:b]
        if np.isnan(s).any() or len(s) < 40:
            continue
        j.append(float(np.mean(np.abs(np.diff(s))) * 1200))
        g.append(float(np.mean(np.abs(np.diff(s, 2))) * 1200))
    if not j:
        return None
    return {"jitter": float(np.median(j)), "glide": float(np.median(g))}


def pair(a_path, a_start, b_path, b_start, tag, step=10, n=12):
    ja, jb, ga, gb = [], [], [], []
    for i in range(n):
        s = a_start + i * step
        ra = jitter_glide(a_path, s)
        rb = jitter_glide(b_path, s + (b_start - a_start))
        if ra and rb:
            ja.append(ra["jitter"]); jb.append(rb["jitter"])
            ga.append(ra["glide"]); gb.append(rb["glide"])
    if len(ja) < 5:
        print(tag, "insufficient windows")
        return None
    pj = float(wilcoxon(ja, jb).pvalue) if len(ja) >= 5 else float("nan")
    pg = float(wilcoxon(ga, gb).pvalue) if len(ga) >= 5 else float("nan")
    out = {"tag": tag, "n": len(ja),
           "jitter_real": float(np.median(ja)), "jitter_conv": float(np.median(jb)),
           "jitter_delta_pct": float(100 * (np.median(jb) - np.median(ja)) / np.median(ja)), "jitter_p": pj,
           "glide_real": float(np.median(ga)), "glide_conv": float(np.median(gb)),
           "glide_delta_pct": float(100 * (np.median(gb) - np.median(ga)) / np.median(ga)), "glide_p": pg}
    print(tag, json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in out.items()}))
    return out


if __name__ == "__main__":
    res = {"key_shift": key_shift()}
    # B (AI cover of Fa Ru Xue) vs S (Jay) - different singers, same song
    res["B_vs_S"] = pair("work/stems/htdemucs/s_source/vocals.wav", 60.0,
                         "work/stems/htdemucs/b_ai_sunyanzi/vocals.wav", 59.5, "B vs S", 8, 12)
    # Y (lead timbre) vs S (same performance)
    res["Y_vs_S"] = pair("audio/clips/S_59_73.wav", 0.5, "audio/clips/Y_59_73.wav", 0.5, "Y vs S", 1, 12)
    json.dump(res, open("results/jitter_glide_pairs.json", "w"), indent=1)
    print("wrote results/jitter_glide_pairs.json")
