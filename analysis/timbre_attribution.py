"""Layer attribution: does the AI cover's timbre belong to the target singer,
and does its timing belong to the source singer?"""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audio_io import decode

SR = 16000
WORK = "work/stems"

INPUTS = {
    "S_jay":        ("work/stems/htdemucs/s_source/vocals.wav", "source singer (Jay Chou)"),
    "B_ai":         ("work/stems/htdemucs/b_ai_sunyanzi/vocals.wav", "AI cover (Sun Yanzi voice)"),
    "SY_yujian":    ("work/stems/htdemucs/SY_yujian/vocals.wav", "Sun Yanzi, real recording 1"),
    "SY_tianhei":   ("work/stems/htdemucs/SY_tianhei/vocals.wav", "Sun Yanzi, real recording 2"),
    "Y_lead":       ("audio/clips/Y_59_73.wav", "converted: Jay's performance, lead's timbre"),
    "LEAD_ref":     ("voice/raw/2026-12-01_2246.m4a", "the lead's own recording (reference)"),
}


def ensure_stems():
    for name, (path, _) in INPUTS.items():
        if path.startswith("work/stems") and not os.path.exists(path):
            src = {"SY_yujian": "audio/raw/sy_BV1TA411d7hX.m4a",
                   "SY_tianhei": "audio/raw/sy_BV1fYEx6nECo.m4a"}.get(name)
            if not src:
                continue
            wav = "work/full/%s.wav" % name
            os.makedirs("work/full", exist_ok=True)
            x, sr = decode(src, 44100)
            import soundfile as sf
            sf.write(wav, x, sr)
            subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs",
                            "--two-stems=vocals", "-o", "work/stems", wav],
                           check=True, capture_output=True)
            print("separated", name)


def voiced_frames(path, sr=SR):
    import parselmouth
    from parselmouth.praat import call
    x, _ = decode(path, sr)
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=sr)
    p = call(snd, "To Pitch", 0.01, 75, 600)
    f0 = p.selected_array["frequency"]
    return x, f0, (f0 > 0)


def features(path, max_s=60.0):
    import librosa
    x, f0, v = voiced_frames(path)
    n = min(len(x), int(max_s * SR))
    x = x[:n]
    S = np.abs(librosa.stft(x, n_fft=2048, hop_length=160))
    mfcc = librosa.feature.mfcc(S=librosa.power_to_db(librosa.feature.melspectrogram(S=S**2, sr=SR, n_mels=64)), n_mfcc=20)
    m = min(S.shape[1], len(v), mfcc.shape[1])
    vv = v[:m]
    if vv.sum() < 50:
        vv = np.ones(m, dtype=bool)
    band = librosa.fft_frequencies(sr=SR, n_fft=2048)
    keep = (band >= 80) & (band <= 7600)
    ltas = np.log(S[keep][:, :m][:, vv].mean(axis=1) + 1e-9)
    # resample LTAS to a fixed 40-point log grid
    ltas = np.interp(np.linspace(0, len(ltas) - 1, 40), np.arange(len(ltas)), ltas)
    return {
        "mfcc_mean": mfcc[:, :m][:, vv].mean(axis=1),
        "mfcc_std": mfcc[:, :m][:, vv].std(axis=1),
        "ltas": ltas,
        "median_f0": float(np.median(f0[f0 > 0])),
        "voiced_ratio": float(v.mean()),
    }


def main():
    ensure_stems()
    feats = {}
    for name, (path, _) in INPUTS.items():
        if not os.path.exists(path):
            print("skip (missing):", name, path)
            continue
        feats[name] = features(path)
        print("features:", name, "median F0 %.0f Hz" % feats[name]["median_f0"])

    names = list(feats)
    M = np.vstack([np.concatenate([feats[n]["mfcc_mean"], feats[n]["mfcc_std"], feats[n]["ltas"]]) for n in names])
    Mz = (M - M.mean(axis=0)) / (M.std(axis=0) + 1e-9)
    norms = np.linalg.norm(Mz, axis=1, keepdims=True) + 1e-9
    U = Mz / norms
    D = 1 - U @ U.T

    print("\n=== timbre distance (0 = identical, higher = further) ===")
    print("%-12s" % "" + "".join("%12s" % n for n in names))
    for i, n in enumerate(names):
        print("%-12s" % n + "".join("%12.3f" % D[i, j] for j in range(len(names))))

    out = {"names": names, "distance": D.round(4).tolist(),
           "median_f0": {n: round(feats[n]["median_f0"], 1) for n in names},
           "notes": "MFCC mean+std + LTAS on voiced frames, z-scored across files, cosine distance"}
    os.makedirs("results", exist_ok=True)
    json.dump(out, open("results/timbre_attribution.json", "w"), indent=1)
    print("\nwrote results/timbre_attribution.json")


if __name__ == "__main__":
    main()
