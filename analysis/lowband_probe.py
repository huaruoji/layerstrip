import sys, numpy as np
sys.path.insert(0, "analysis")
from audio_io import decode
import librosa

SR = 16000
def lowband_env(path):
    y, _ = decode(path, SR)
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512))
    fr = librosa.fft_frequencies(sr=SR, n_fft=2048)
    band = (fr >= 40) & (fr <= 200)
    e = S[band].sum(axis=0)
    e = e - e.mean()
    return e / (np.linalg.norm(e) + 1e-9)

a = lowband_env("audio/raw/s_source.m4a")   # S
b = lowband_env("audio/raw/b_ai_sunyanzi.m4a")  # B
c = lowband_env("audio/raw/a_human.m4a")    # A

def best_lag(x, y, max_lag_s=30):
    ml = int(max_lag_s * SR / 512)
    n = min(len(x), len(y))
    best = (-9, 0)
    for d in range(-ml, ml + 1, 2):
        if d >= 0:
            q = y[:n-d]; p = x[d:d+len(q)]
        else:
            q = y[-d:]; p = x[:len(q)]
        if len(p) < 200: continue
        r = float(np.dot(p, q))
        if r > best[0]: best = (r, d)
    return {"corr": round(best[0], 3), "lag_s": round(best[1]*512/SR, 2)}

print("S vs B low-band (40-200 Hz) onset env:", best_lag(a, b))
print("S vs A low-band:", best_lag(a, c))
print("frames: S %d (%.1fs), B %d (%.1fs), A %d (%.1fs)" % (
  len(a), len(a)*512/SR, len(b), len(b)*512/SR, len(c), len(c)*512/SR))
