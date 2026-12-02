"""Prepare deck audio: mix excerpts, sustained-vowel pair, loudness normalisation."""
import json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "analysis"))
from audio_io import decode, decode_window
import parselmouth
from parselmouth.praat import call

SR = 44100
OUT = "audio/deck"
os.makedirs(OUT, exist_ok=True)
TARGET_RMS = 10 ** (-20 / 20)


def write(name, x, sr=SR):
    x = x - x.mean()
    rms = float(np.sqrt((x ** 2).mean())) + 1e-12
    y = x * (TARGET_RMS / rms)
    peak = float(np.abs(y).max())
    if peak > 0.89:
        y *= 0.89 / peak
    sf.write(os.path.join(OUT, name), y.astype("float32"), sr)
    print("%-26s %.1fs rms %.3f peak %.3f" % (name, len(y) / sr, float(np.sqrt((y ** 2).mean())), float(np.abs(y).max())))


def mix(name, src, start, dur):
    x, sr = decode_window(src, start, dur, SR)
    write(name, x, sr)


def longest_stable_vowel(path, want=2.0):
    x, sr = decode(path, 16000)
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=16000)
    f0 = call(snd, "To Pitch", 0.01, 75, 600).selected_array["frequency"]
    v = f0 > 0
    runs, start = [], None
    for i, flag in enumerate(v):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            runs.append((start, i)); start = None
    if start is not None:
        runs.append((start, len(v)))
    best = (0, 0, 0)
    for a, b in runs:
        if b - a < int(want * 100) + 20:
            continue
        seg = f0[a:b]
        cents = 1200 * np.log2(seg / np.median(seg))
        stable = np.abs(cents) < 60
        # longest stable stretch
        run, s0 = 0, None
        for i, ok in enumerate(stable):
            if ok:
                run += 1
                if s0 is None: s0 = i
                if run > best[0]:
                    best = (run, a + s0, a + i)
            else:
                run, s0 = 0, None
    frames, a, b = best
    if frames < int(want * 100):
        mid = (a + b) // 2 if frames else 1000
        a, b = mid - int(want * 50), mid + int(want * 50)
    mid = (a + b) // 2
    start_s = max(0.0, mid / 100.0 - want / 2)
    return start_s, want, float(np.median(f0[a:b])) if frames else None


def vowel_pair():
    for name, src in [("s6_vowel_real_2s.wav", "work/stems/htdemucs/SY_yujian/vocals.wav"),
                      ("s6_vowel_ai_2s.wav", "work/stems/htdemucs/b_ai_sunyanzi/vocals.wav")]:
        start, dur, f0m = longest_stable_vowel(src)
        x, sr = decode_window(src, start, dur, SR)
        write(name, x, sr)
        print("   from %s at %.1fs, median F0 %.0f Hz" % (os.path.basename(src), start, f0m or -1))


if __name__ == "__main__":
    mix("s1_S_mix_14s.wav", "audio/raw/s_source.m4a", 59.0, 14.0)
    mix("s1_B_mix_14s.wav", "audio/raw/b_ai_sunyanzi.m4a", 58.0, 14.0)
    mix("s5_B_mix_14s.wav", "audio/raw/b_ai_sunyanzi.m4a", 58.0, 14.0)
    vowel_pair()
    # re-normalise the existing dry clips so the A/B set matches
    for f in ["s4_S_10s.wav", "s4_B_10s.wav", "s4_Y_10s.wav", "s6_Y_range_5s.wav"]:
        p = os.path.join(OUT, f)
        if os.path.exists(p):
            x, sr = sf.read(p, dtype="float32")
            write(f, x, sr)
