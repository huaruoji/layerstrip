"""Aligned comparison of two vocal-stem windows: F0, onsets, breaths, figure."""
import argparse, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from audio_io import decode_window

SR = 16000

def f0_of(x, floor=75, ceiling=600, step=0.01):
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(x.astype("float64"), sampling_frequency=SR)
    p = call(snd, "To Pitch", step, floor, ceiling)
    return p.selected_array["frequency"]

def onsets_of(x):
    import librosa
    env = librosa.onset.onset_strength(y=x, sr=SR)
    fr = librosa.onset.onset_detect(onset_envelope=env, sr=SR, units="frames", backtrack=False)
    return librosa.frames_to_time(fr, sr=SR)

def breaths_of(f0, step=0.01, min_gap=0.12):
    v = f0 > 0
    idx = np.flatnonzero(v)
    if idx.size == 0: return []
    lo, hi, out, run = idx[0], idx[-1], [], 0
    for i in range(lo, hi + 1):
        if not v[i]: run += 1
        else:
            if run * step >= min_gap: out.append(round((i - run) * step, 2))
            run = 0
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--a-start", type=float, required=True)
    ap.add_argument("--b", required=True); ap.add_argument("--b-start", type=float, required=True)
    ap.add_argument("--dur", type=float, default=12.0)
    ap.add_argument("--semitone", type=float, default=0.0)
    ap.add_argument("--tag", default="pair")
    ap.add_argument("--a-label")
    ap.add_argument("--b-label")
    a = ap.parse_args()

    xa, _ = decode_window(a.a, a.a_start, a.dur, SR)
    xb, _ = decode_window(a.b, a.b_start, a.dur, SR)
    fa, fb = f0_of(xa), f0_of(xb) * (2 ** (a.semitone / 12.0))
    n = min(len(fa), len(fb))
    both = (fa[:n] > 0) & (fb[:n] > 0)
    r = float(np.corrcoef(fa[:n][both], fb[:n][both])[0, 1]) if both.sum() > 20 else None
    oa, ob = onsets_of(xa), onsets_of(xb)
    br_a, br_b = breaths_of(f0_of(xa)), breaths_of(f0_of(xb))

    import librosa
    ea = librosa.onset.onset_strength(y=xa, sr=SR); eb = librosa.onset.onset_strength(y=xb, sr=SR)
    m = min(len(ea), len(eb)); ea, eb = ea[:m]-ea[:m].mean(), eb[:m]-eb[:m].mean()
    c = np.correlate(ea, eb, mode="full")
    lag = int(np.argmax(c) - (len(eb)-1))
    rep = {"tag": a.tag, "dur_s": a.dur, "semitone_applied": a.semitone,
           "f0_r": round(r, 3) if r else None, "f0_frames": int(both.sum()),
           "a": {"median_f0": round(float(np.median(fa[fa>0])), 1),
                 "n_onsets": int(len(oa)), "breaths_s": br_a},
           "b": {"median_f0": round(float(np.median(fb[fb>0])), 1),
                 "n_onsets": int(len(ob)), "breaths_s": br_b},
           "onset_lag_ms": round(lag*512/SR*1000, 1),
           "onset_env_r": round(float(np.max(c)/(np.linalg.norm(ea)*np.linalg.norm(eb)+1e-9)), 3)}
    os.makedirs("results", exist_ok=True)
    json.dump(rep, open("results/%s.json" % a.tag, "w"), indent=2)

    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t = np.arange(n) * 0.01
    fig, ax = plt.subplots(2, 1, figsize=(10, 5.2), dpi=170, sharex=True)
    ax[0].plot(t, np.where(fa[:n] > 0, fa[:n], np.nan), lw=1.1, label=a.a_label or "S (source)")
    pitch_label = (f"B (AI, shifted {a.semitone:+.1f} st)" if a.b_label is None
                   else f"{a.b_label} ({a.semitone:+.1f} st)" if a.semitone else a.b_label)
    ax[0].plot(t, np.where(fb[:n] > 0, fb[:n], np.nan), lw=1.1, label=pitch_label)
    ax[0].set_ylabel("F0 (Hz)"); ax[0].legend(frameon=False, fontsize=8)
    ta = np.arange(len(xa)) / SR
    tb = np.arange(len(xb)) / SR
    ax[1].plot(ta, np.abs(xa), lw=0.5, alpha=0.85, label=a.a_label or "S vocal")
    ax[1].plot(tb, np.abs(xb), lw=0.5, alpha=0.55, label=a.b_label or "B vocal")
    ax[1].set_ylabel("|waveform|"); ax[1].set_xlabel("time (s)"); ax[1].legend(frameon=False, fontsize=8)
    for x in br_a: ax[1].axvline(x, color="tab:blue", lw=0.4, alpha=0.25)
    for x in br_b: ax[1].axvline(x, color="tab:orange", lw=0.4, alpha=0.25)
    for a2 in ax:
        for s in ("top", "right"): a2.spines[s].set_visible(False)
    os.makedirs("figures", exist_ok=True)
    fig.tight_layout(); fig.savefig("figures/%s_aligned.png" % a.tag)
    print(json.dumps(rep, indent=2, ensure_ascii=False))
    print("wrote figures/%s_aligned.png" % a.tag)

if __name__ == "__main__":
    main()
