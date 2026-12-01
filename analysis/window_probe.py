"""Windowed comparison on vocal stems.

Example:
  python analysis/window_probe.py --a audio/raw/s_source.m4a --a-start 151.6 \
      --b audio/raw/b_ai_sunyanzi.m4a --b-start 136.2 --dur 12 --tag s_b
"""
import argparse, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from audio_io import decode_window


def separate_vocals(wav_path, outdir):
    name = os.path.splitext(os.path.basename(wav_path))[0]
    target = os.path.join(outdir, "htdemucs", name, "vocals.wav")
    if not os.path.exists(target):
        subprocess.run([sys.executable, "-m", "demucs", "-n", "htdemucs",
                        "--two-stems=vocals", "-o", outdir, wav_path],
                       check=True, capture_output=True)
    return target


def f0_of(x, sr, floor=75, ceiling=600, step=0.01):
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=sr)
    p = call(snd, "To Pitch", step, floor, ceiling)
    return p.selected_array["frequency"]


def onsets_of(x, sr):
    import librosa
    env = librosa.onset.onset_strength(y=x, sr=sr)
    fr = librosa.onset.onset_detect(onset_envelope=env, sr=sr, units="frames", backtrack=False)
    return librosa.frames_to_time(fr, sr=sr), env


def analyse(path, sr=16000):
    # demucs writes stereo 44.1 kHz; downmix and resample through the bundled ffmpeg
    from audio_io import decode
    x, _ = decode(path, sr)
    f0 = f0_of(x, sr)
    on, env = onsets_of(x, sr)
    v = f0 > 0
    return {"f0": f0, "voiced": v, "onsets": on, "env": env,
            "median_f0": float(np.median(f0[v])) if v.any() else None,
            "voiced_ratio": float(v.mean())}


def stats(fa, fb):
    n = min(len(fa), len(fb))
    both = (fa[:n] > 0) & (fb[:n] > 0)
    if both.sum() < 10:
        return {"n": int(both.sum()), "r": None}
    return {"n": int(both.sum()),
            "r": float(np.corrcoef(fa[:n][both], fb[:n][both])[0, 1]),
            "mae_hz": float(np.mean(np.abs(fa[:n][both] - fb[:n][both])))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--a-start", type=float, required=True)
    ap.add_argument("--b", required=True); ap.add_argument("--b-start", type=float, required=True)
    ap.add_argument("--dur", type=float, default=12.0)
    ap.add_argument("--tag", default="pair")
    a = ap.parse_args()

    os.makedirs("work/windows", exist_ok=True)
    os.makedirs("work/separated", exist_ok=True)
    os.makedirs("results", exist_ok=True)

    paths = {}
    for key, src, start in (("a", a.a, a.a_start), ("b", a.b, a.b_start)):
        wav = os.path.join("work/windows", "%s_%s_%.1f.wav" % (a.tag, key, start))
        x, sr = decode_window(src, start, a.dur, 16000)
        import soundfile as sf
        sf.write(wav, x, sr)
        paths[key] = separate_vocals(wav, "work/separated")
    print("vocal stems:", paths)

    ra, rb = analyse(paths["a"]), analyse(paths["b"])
    rep = {"tag": a.tag, "dur_s": a.dur,
           "a": {"file": a.a, "start_s": a.a_start, "median_f0_hz": ra["median_f0"],
                 "voiced_ratio": ra["voiced_ratio"], "n_onsets": int(len(ra["onsets"]))},
           "b": {"file": a.b, "start_s": a.b_start, "median_f0_hz": rb["median_f0"],
                 "voiced_ratio": rb["voiced_ratio"], "n_onsets": int(len(rb["onsets"]))},
           "f0": stats(ra["f0"], rb["f0"])}
    with open("results/%s.json" % a.tag, "w") as f:
        json.dump(rep, f, indent=2)
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
