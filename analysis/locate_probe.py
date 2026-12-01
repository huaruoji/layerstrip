import sys, numpy as np
sys.path.insert(0, "analysis")
from audio_io import decode
import librosa
SR, HOP = 16000, 512

def env(path):
    y, _ = decode(path, SR)
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=HOP))
    fr = librosa.fft_frequencies(sr=SR, n_fft=2048)
    band = (fr >= 40) & (fr <= 200)
    e = S[band].sum(axis=0)
    return (e - e.mean()) / (np.linalg.norm(e - e.mean()) + 1e-9)

E = {"S": env("audio/raw/s_source.m4a"), "B": env("audio/raw/b_ai_sunyanzi.m4a")}
print({k: "%.1fs" % (len(v)*HOP/SR) for k, v in E.items()})

def local_match(big, small, region=None):
    """For each window of 'small', find best matching offset inside 'big'."""
    L = len(small)
    if region:
        lo, hi = [int(r*SR/HOP) for r in region]
    else:
        lo, hi = 0, len(big) - L
    best = (-9, None)
    for start in range(lo, hi, 4):   # 128 ms step
        seg = big[start:start+L]
        if len(seg) < L: break
        seg = seg - seg.mean()
        nrm = np.linalg.norm(seg) + 1e-9
        r = float(np.dot(seg, small) / nrm)
        if r > best[0]: best = (r, start)
    return best

print("B window -> (best position in S, r)")
for bsec in (20, 40, 60, 80, 100, 120, 140, 160, 180):
    i = int(bsec*SR/HOP); L = int(10*SR/HOP)
    if i+L > len(E["B"]): break
    w = E["B"][i:i+L]
    w = w - w.mean()
    r, pos = local_match(E["S"], w / (np.linalg.norm(w)+1e-9))
    print("  B %3ds -> S %6.1fs  r=%.3f" % (bsec, (pos or 0)*HOP/SR, r))
