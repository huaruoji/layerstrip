"""Slide a source-vocal window across another vocal stem; report F0 correlation vs position."""
import argparse, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from audio_io import decode

SR = 16000

def f0_of(x, sr=SR, floor=75, ceiling=600, step=0.01):
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=sr)
    p = call(snd, "To Pitch", step, floor, ceiling)
    return p.selected_array["frequency"]

def r_of(fa, fb, semitones=0.0):
    n = min(len(fa), len(fb))
    a, b = fa[:n], fb[:n] * (2 ** (semitones / 12.0))
    both = (a > 0) & (b > 0)
    if both.sum() < 20: return None, int(both.sum())
    return float(np.corrcoef(a[both], b[both])[0, 1]), int(both.sum())

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stem-a", required=True); ap.add_argument("--a-start", type=float, required=True)
    ap.add_argument("--stem-b", required=True)
    ap.add_argument("--dur", type=float, default=12.0)
    ap.add_argument("--step", type=float, default=2.0)
    ap.add_argument("--tag", default="scan")
    ap.add_argument("--semitone-scan", action="store_true")
    a = ap.parse_args()

    xa, _ = decode(a.stem_a, SR)
    xb, _ = decode(a.stem_b, SR)
    i = int(a.a_start * SR); L = int(a.dur * SR)
    fa = f0_of(xa[i:i+L])

    rows = []
    va = float((fa > 0).mean())
    for start in np.arange(0, max(0.0, len(xb)/SR - a.dur), a.step):
        j = int(start * SR)
        fb = f0_of(xb[j:j+L])
        vb = float((fb > 0).mean())
        best = (-9, 0.0, 0)
        shifts = np.arange(-5, 5.01, 0.5) if a.semitone_scan else [0.0]
        for st in shifts:
            r, n = r_of(fa, fb, st)
            if r is not None and r > best[0]: best = (r, st, n)
        rows.append({"b_start_s": round(float(start), 1), "r": round(best[0], 3),
                     "semitones": best[1], "n": best[2],
                     "voiced_a": round(va, 2), "voiced_b": round(vb, 2),
                     "usable": bool(best[2] >= 300 and vb >= 0.25)})
    rows.sort(key=lambda d: -d["r"])
    print(json.dumps({"stem_a": a.stem_a, "a_start_s": a.a_start, "dur": a.dur,
                      "top5": rows[:5]}, indent=2))
    os.makedirs("results", exist_ok=True)
    json.dump(rows, open("results/%s.json" % a.tag, "w"), indent=1)

if __name__ == "__main__":
    main()
