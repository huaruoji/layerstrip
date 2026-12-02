"""Map the AI cover's timeline onto the source: where were the 100 s cut?"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_io import decode
import parselmouth
from parselmouth.praat import call

SR = 16000
WIN = 12.0

def f0_of(x):
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=SR)
    return call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]

def r_between(a, b):
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    m = (a > 0) & (b > 0)
    if m.sum() < 200:
        return None
    return float(np.corrcoef(a[m], b[m])[0, 1])

S, _ = decode("work/stems/htdemucs/s_source/vocals.wav", SR)
B, _ = decode("work/stems/htdemucs/b_ai_sunyanzi/vocals.wav", SR)
fS = f0_of(S)

rows = []
for b_start in np.arange(0, len(B)/SR - WIN, 6.0):
    fb = f0_of(B[int(b_start*SR): int((b_start+WIN)*SR)])
    if (fb > 0).mean() < 0.25:
        continue
    best = (-9, None, None)
    for s_start in np.arange(0, len(S)/SR - WIN, 2.0):
        fs = fS[int(s_start*100): int((s_start+WIN)*100)]  # F0 frames are 10 ms
        r = r_between(fs, fb)
        if r is not None and r > best[0]:
            best = (r, s_start, fs)
    if best[1] is None:
        continue
    fs = best[2]
    n = min(len(fs), len(fb))
    fs, fb2 = fs[:n], fb[:n]
    both = (fs > 0) & (fb2 > 0)
    ratio = float(np.median(fb2[both] / fs[both]))
    rows.append({"b_start": round(float(b_start), 1), "s_best": round(float(best[1]), 1),
                 "r": round(best[0], 3), "f0_ratio": round(ratio, 3),
                 "cents": round(1200*np.log2(ratio), 1)})

rows.sort(key=lambda d: d["b_start"])
print("b_start  s_best    r    ratio  cents")
for d in rows:
    print("%7.1f %7.1f %6.3f  %5.3f %+7.1f" % (d["b_start"], d["s_best"], d["r"], d["f0_ratio"], d["cents"]))
os.makedirs("results", exist_ok=True)
json.dump(rows, open("results/timeline_map.json", "w"), indent=1)
print("\nwindows:", len(rows), "median r %.3f" % np.median([d["r"] for d in rows]))
