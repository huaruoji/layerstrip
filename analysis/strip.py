"""Extract timing / pitch / timbre features from one vocal take."""
import argparse, json, subprocess, tempfile, os
import numpy as np

SR = 16000


def decode(path, sr=SR):
    """Decode any audio file to mono float32 at sr, using bundled ffmpeg if needed."""
    import imageio_ffmpeg, soundfile as sf
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", path,
                    "-ac", "1", "-ar", str(sr), tmp.name], check=True)
    x, _ = sf.read(tmp.name, dtype="float32")
    os.unlink(tmp.name)
    return x, sr


def timing(x, sr):
    import librosa
    env = librosa.onset.onset_strength(y=x, sr=sr)
    frames = librosa.onset.onset_detect(onset_envelope=env, sr=sr, units="frames",
                                       backtrack=False)
    onsets = librosa.frames_to_time(frames, sr=sr)
    return [round(float(t), 3) for t in onsets]


def pitch(x, sr, floor=75.0, ceiling=600.0, step=0.01):
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=sr)
    p = call(snd, "To Pitch", step, floor, ceiling)
    f0 = p.selected_array["frequency"]
    voiced = f0 > 0
    out = {"f0_hz": [round(float(v), 2) for v in f0],
           "voiced": voiced.astype(int).tolist(),
           "time_step_s": step,
           "voiced_ratio": round(float(voiced.mean()), 4)}
    if voiced.any():
        out.update({"f0_median_hz": round(float(np.median(f0[voiced])), 2),
                    "f0_min_hz": round(float(f0[voiced].min()), 2),
                    "f0_max_hz": round(float(f0[voiced].max()), 2)})
    return out


def breaths(pitch_out, min_gap_s=0.12):
    """Unvoiced runs inside the sung region, as {start_s, dur_s}."""
    v = np.array(pitch_out["voiced"], dtype=bool)
    step = pitch_out["time_step_s"]
    idx = np.flatnonzero(v)
    if idx.size == 0:
        return []
    lo, hi = idx[0], idx[-1]
    gaps, run = [], 0
    for i in range(lo, hi + 1):
        if not v[i]:
            run += 1
        else:
            if run * step >= min_gap_s:
                gaps.append({"start_s": round((i - run) * step, 3),
                             "dur_s": round(run * step, 3)})
            run = 0
    return gaps


def timbre(x, sr):
    import librosa
    S = np.abs(librosa.stft(x, n_fft=2048, hop_length=160))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=2048)
    centroid = librosa.feature.spectral_centroid(S=S, sr=sr)[0]
    flatness = librosa.feature.spectral_flatness(S=S)[0]
    rolloff = librosa.feature.spectral_rolloff(S=S, sr=sr, roll_percent=0.85)[0]
    band = (freqs >= 4000) & (freqs <= 8000)
    total = S.sum(axis=0) + 1e-9
    hi = S[band].sum(axis=0) / total
    return {"centroid_hz": round(float(centroid.mean()), 1),
            "flatness": round(float(flatness.mean()), 6),
            "rolloff85_hz": round(float(rolloff.mean()), 1),
            "band4_8k_ratio": round(float(hi.mean()), 4)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sr", type=int, default=SR)
    a = ap.parse_args()
    x, sr = decode(a.input, a.sr)
    p = pitch(x, sr)
    data = {"input": os.path.abspath(a.input), "sr": sr,
            "duration_s": round(len(x) / sr, 3),
            "timing": {"onsets_s": timing(x, sr)},
            "pitch": {k: v for k, v in p.items() if k not in ("f0_hz", "voiced")},
            "breaths": breaths(p),
            "timbre": timbre(x, sr)}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(data, open(a.out, "w"), indent=2, ensure_ascii=False)
    print(json.dumps({"duration_s": data["duration_s"], "pitch": data["pitch"],
                      "n_breaths": len(data["breaths"]), "timbre": data["timbre"]}, indent=2))
    print("wrote", a.out)


if __name__ == "__main__":
    main()
