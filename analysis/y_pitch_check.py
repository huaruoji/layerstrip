"""Check whether the -4/-7 clips are rigid pitch shifts (formants move) or model transpositions."""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_io import decode
import parselmouth, librosa
from parselmouth.praat import call
from scipy.fft import dct
from scipy.signal import periodogram

SR = 16000


def analyse(path):
    x, _ = decode(path, SR)
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=SR)
    f = call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]
    fm = call(snd, "To Formant (burg)", 0.005, 5, 5500, 0.025, 50)
    xs = fm.xs(); m = min(len(xs), len(f)); idx = np.flatnonzero(f[:m] > 0)[::4]
    f1 = np.array([fm.get_value_at_time(1, xs[i]) for i in idx])
    f2 = np.array([fm.get_value_at_time(2, xs[i]) for i in idx])
    ok = np.isfinite(f1) & np.isfinite(f2) & (f1 > 150) & (f1 < 1200) & (f2 > 600) & (f2 < 3500)
    hnr = call(snd, "To Harmonicity (cc)", 0.01, 75, 0.1, 1.0).values[0]
    v = f > 0; n = min(len(v), len(hnr)); v2, hnr2 = v[:n], hnr[:n]
    S = np.abs(librosa.stft(x, n_fft=2048, hop_length=160)); mm = min(S.shape[1], len(v)); S2, vv = S[:, :mm], v[:mm]
    fr = librosa.fft_frequencies(sr=SR, n_fft=2048); keep = (fr >= 80) & (fr <= 7600); hi = (fr >= 4000) & (fr <= 8000)
    mel = librosa.feature.melspectrogram(y=x, sr=SR, n_fft=512, hop_length=160, n_mels=32, fmin=300, fmax=4000)
    md = librosa.power_to_db(mel + 1e-10)
    runs = []; st = None
    for i, flag in enumerate(v):
        if flag and st is None: st = i
        elif not flag and st is not None:
            if i - st >= 30: runs.append((st, i))
            st = None
    pw = []
    for a, b in runs:
        s2 = md[:, a:b]
        if s2.shape[1] < 30: continue
        for row in dct(s2, axis=0, norm="ortho")[1:7]:
            d = row - np.linspace(row[0], row[-1], len(row))
            if len(d) < 32: continue
            fr2, p = periodogram(d, fs=100.0, window="hann"); band = (fr2 >= 10) & (fr2 <= 30)
            if band.any(): pw.append(float(p[band].sum()))
    return {"f0_med": round(float(np.median(f[v])), 1),
            "f1": round(float(np.median(f1[ok])), 1) if ok.any() else None,
            "f2": round(float(np.median(f2[ok])), 1) if ok.any() else None,
            "hnr": round(float(np.nanmedian(hnr2[v2])), 2),
            "hi4_8k": round(float(S2[hi][:, vv].sum() / (S2[keep][:, vv].sum() + 1e-9)), 4),
            "env": round(float(np.median(pw)), 3) if pw else None}


res = {}
for name, p in [("S", "audio/clips/S_59_73.wav"), ("Y0", "audio/clips/Y_59_73.wav"),
                ("Y-4", "audio/clips/Y_59_73_minus4.wav"), ("Y-7", "audio/clips/Y_59_73_minus7.wav")]:
    res[name] = analyse(p)
    print(name, res[name])
print("")
print("F1 ratio Y-4/Y0 = %.3f ; rigid -4 st would be %.3f" % (res["Y-4"]["f1"] / res["Y0"]["f1"], 2 ** (-4 / 12)))
print("F1 ratio Y-7/Y0 = %.3f ; rigid -7 st would be %.3f" % (res["Y-7"]["f1"] / res["Y0"]["f1"], 2 ** (-7 / 12)))
json.dump(res, open("results/y_pitch_check.json", "w"), indent=1)
print("wrote results/y_pitch_check.json")
