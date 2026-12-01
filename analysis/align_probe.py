import sys, numpy as np
sys.path.insert(0, "analysis")
from audio_io import decode
import librosa

SR = 16000
def chroma(path):
    y, _ = decode(path, SR)
    c = librosa.feature.chroma_cens(y=y, sr=SR, hop_length=512)
    return c, y

cs, ys = chroma("audio/raw/s_source.m4a")
cb, yb = chroma("audio/raw/b_ai_sunyanzi.m4a")
print("chroma frames", cs.shape, cb.shape, "=%.1fs / %.1fs" % (cs.shape[1]*512/SR, cb.shape[1]*512/SR))

# global lag by cross-correlating the mean over time of each chroma (cheap sanity)
n = min(cs.shape[1], cb.shape[1])
a, b = cs[:, :n], cb[:, :n]

# sliding normalized similarity: find offset d that maximizes mean dot product
best = (-1, 0)
for d in range(-600, 601, 10):
    if d >= 0:
        x, y2 = a[:, d:], b[:, :n-d]
    else:
        x, y2 = a[:, :n+d], b[:, -d:]
    if x.shape[1] < 100: continue
    s = float(np.mean(np.sum(x*y2, axis=0) / (np.linalg.norm(x, axis=0)*np.linalg.norm(y2, axis=0) + 1e-9)))
    if s > best[0]: best = (s, d)
print("best offset: %.1f s, similarity %.3f" % (best[1]*512/SR, best[0]))

# loudest sustained 12 s window in B
env = librosa.feature.rms(y=yb, frame_length=2048, hop_length=512)[0]
win = int(12*SR/512)
sm = np.convolve(env, np.ones(win)/win, mode="valid")
i = int(np.argmax(sm))
b_start = i*512/SR
print("B window: %.1f-%.1f s (rms %.3f)" % (b_start, b_start+12, sm[i]))
print("mapped S start: %.1f s" % (b_start + best[1]*512/SR))
