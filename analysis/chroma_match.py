import sys, numpy as np
sys.path.insert(0, "analysis")
from audio_io import decode
import librosa
SR, HOP = 16000, 512

def chroma(path):
    y, _ = decode(path, SR)
    c = librosa.feature.chroma_cens(y=y, sr=SR, hop_length=HOP)
    return c / (np.linalg.norm(c, axis=0, keepdims=True) + 1e-9)

C = {"S": chroma("audio/raw/s_source.m4a"), "B": chroma("audio/raw/b_ai_sunyanzi.m4a")}
print({k: "%.1fs" % (v.shape[1]*HOP/SR) for k, v in C.items()})

def match(big, small):
    L = small.shape[1]
    score, pos = -9, None
    for s in range(0, big.shape[1]-L, 2):
        seg = big[:, s:s+L]
        r = float(np.mean(np.sum(seg*small, axis=0)))
        if r > score: score, pos = r, s
    return pos, score

print("B window (10 s) -> best S position, mean cosine")
for bsec in (20, 40, 60, 80, 100, 120, 140, 160, 180):
    i = int(bsec*SR/HOP); L = int(10*SR/HOP)
    if i+L > C["B"].shape[1]: break
    pos, r = match(C["S"], C["B"][:, i:i+L])
    print("  B %3ds -> S %6.1fs  cos=%.3f" % (bsec, pos*HOP/SR, r))
