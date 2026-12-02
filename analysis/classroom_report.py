"""Measure the three classroom clips and export figures, playback settings and audio."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import parselmouth
import soundfile as sf
from scipy.signal import butter, sosfiltfilt


ROOT = Path(__file__).resolve().parents[1]
STEP = 0.01
COMPARISON = Path("data/classroom.json")
STYLES = {
    "S": ("#174c79", "-", "S · album vocal"),
    "B": ("#ad4b15", "--", "B · circulating cover"),
    "Y": ("#197464", "-.", "Y · self-voice control"),
}


def analyze(path, offset):
    audio, sr = sf.read(path, dtype="float64")
    if audio.ndim != 1 or len(audio) != 14 * sr or not np.isfinite(audio).all():
        raise ValueError(f"Expected a 14-second mono WAV: {path}")

    sound = parselmouth.Sound(audio, sr)
    pitch = sound.to_pitch_ac(time_step=STEP, pitch_floor=65, pitch_ceiling=750,
                             voicing_threshold=0.5)
    raw_f0 = pitch.selected_array["frequency"]
    times = pitch.xs()
    voiced = raw_f0 > 0
    f0 = np.where(voiced, raw_f0, np.nan)
    edges = np.flatnonzero(np.diff(np.r_[False, voiced, False]))
    voiced_runs = edges.reshape(-1, 2)
    gaps = [(times[before], times[after]) for (_, before), (after, _) in
            zip(voiced_runs, voiced_runs[1:]) if (after - before) * STEP >= 0.12]

    harmonicity = sound.to_harmonicity_cc(time_step=STEP, minimum_pitch=65)
    hnr = np.asarray(harmonicity.values)[0].copy()
    hnr[hnr <= -199] = np.nan

    half_window = round(sr * 0.025)
    indices = np.rint(times * sr).astype(int)
    padded = np.pad(audio, half_window)
    frames = np.lib.stride_tricks.sliding_window_view(padded, 2 * half_window)[indices]
    power = np.abs(np.fft.rfft(frames * np.hanning(2 * half_window), n=4096)) ** 2
    freqs = np.fft.rfftfreq(4096, 1 / sr)
    high = (freqs >= 4000) & (freqs < 8000)
    audible = (freqs >= 80) & (freqs < 8000)
    shape = power[:, audible] + 1e-18
    return {
        "audio": audio, "sr": sr, "time": times + offset, "offset": offset,
        "f0": f0, "gaps": [(left + offset, right + offset) for left, right in gaps],
        "high": 100 * power[:, high].sum(axis=1) / shape.sum(axis=1),
        "flatness": np.exp(np.log(shape).mean(axis=1)) / shape.mean(axis=1),
        "hnr": np.interp(times, harmonicity.xs(), hnr, left=np.nan, right=np.nan),
    }


def nearest(track, key, grid):
    times = track["time"]
    indices = np.rint((grid - times[0]) / STEP).astype(int)
    inside = (indices >= 0) & (indices < len(times))
    out = np.full(len(grid), np.nan)
    out[inside] = track[key][indices[inside]]
    return out


def comparison_grid(tracks):
    start = max(track["time"][0] for track in tracks.values())
    stop = min(track["time"][-1] for track in tracks.values())
    return np.arange(np.ceil(start / STEP) * STEP, stop, STEP)


def pitch_measurements(f0):
    measures = {}
    for arm in ("B", "Y"):
        pair = np.isfinite(f0["S"]) & np.isfinite(f0[arm])
        source, target = f0["S"][pair], f0[arm][pair]
        if len(source) < 100:
            raise ValueError(f"Insufficient voiced overlap for {arm}")
        cents = 1200 * np.log2(target / source)
        shift = 200 if arm == "B" else 0
        measures[arm] = {
            "joint_voiced_frames": int(pair.sum()),
            "pearson_r_hz": round(float(np.corrcoef(source, target)[0, 1]), 3),
            "median_signed_cents": round(float(np.median(cents)), 1),
            "display_shift_cents": -shift,
            "median_abs_error_after_display_shift_cents": round(float(np.median(np.abs(cents - shift))), 1),
        }
    return measures


def save_figure(fig, path):
    fig.savefig(path, metadata={"Date": None})
    svg = path.read_text(encoding="utf-8")
    path.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n", encoding="utf-8")
    plt.close(fig)


def plot_pitch(path, grid, f0):
    fig, ax = plt.subplots(figsize=(8.6, 2.65), layout="constrained")
    for arm, (color, style, label) in STYLES.items():
        shift = -2 if arm == "B" else 0
        if shift:
            label += " (−2 st for display)"
        ax.plot(grid, f0[arm] * 2 ** (shift / 12), color=color, linestyle=style,
                label=label, linewidth=1.05)
    ax.set(xlabel="Time on S excerpt (s)", ylabel="Fundamental frequency (Hz)")
    ax.legend(loc="upper left", ncols=3, frameon=False, bbox_to_anchor=(0, 1.20))
    save_figure(fig, path)


def plot_timing(path, tracks, window):
    fig, axes = plt.subplots(3, 1, figsize=(8.6, 3.9), sharex=True, sharey=True, layout="constrained")
    shown = {}
    for ax, (arm, (color, _, label)) in zip(axes, STYLES.items()):
        track = tracks[arm]
        audio, sr, offset = track["audio"], track["sr"], track["offset"]
        start = max(0, int((window[0] - offset) * sr))
        stop = min(len(audio), int((window[1] - offset) * sr))
        samples = audio[start:stop].reshape(-1)
        times = np.arange(start, start + len(samples)) / sr + offset
        ax.plot(times[::6], samples[::6], color=color, linewidth=0.55)
        visible = [(left, right) for left, right in track["gaps"] if left < window[1] and right > window[0]]
        for left, right in visible:
            ax.axvspan(left, right, facecolor=color, alpha=0.15, linewidth=0)
        shown[arm] = [{"start_s": round(left, 3), "end_s": round(right, 3)} for left, right in visible]
        ax.set_ylabel(arm, rotation=0, labelpad=11, fontweight="bold")
    axes[0].set_xlim(*window)
    axes[-1].set_xlabel("Time on S excerpt (s)")
    fig.supylabel("Waveform amplitude")
    save_figure(fig, path)
    return shown


def plot_spectrum(path, grid, tracks, f0):
    common = np.logical_and.reduce([np.isfinite(f0[arm]) for arm in STYLES])
    if common.sum() < 100:
        raise ValueError("Insufficient three-way voiced overlap for spectral comparison")
    metrics = {"high": ("4–8 kHz share (%)", 3), "flatness": ("Spectral flatness", 5),
               "hnr": ("Harmonicity (dB)", 2)}
    fig, axes = plt.subplots(1, len(metrics), figsize=(8.6, 2.65), layout="constrained")
    summary = {arm: {} for arm in STYLES}
    for ax, (key, (label, digits)) in zip(axes, metrics.items()):
        values = [nearest(tracks[arm], key, grid)[common] for arm in STYLES]
        values = [value[np.isfinite(value)] for value in values]
        boxes = ax.boxplot(values, showfliers=False, patch_artist=True)
        ax.set_xticks(range(1, len(STYLES) + 1), list(STYLES))
        for box, arm, value in zip(boxes["boxes"], STYLES, values):
            if not len(value):
                raise ValueError(f"No finite {key} measurements for {arm}")
            box.set_facecolor(STYLES[arm][0])
            box.set_alpha(.35)
            summary[arm][key] = {"median": round(float(np.median(value)), digits), "frames": len(value)}
        ax.set_ylabel(label)
    save_figure(fig, path)
    return int(common.sum()), summary


def export_highpass(name, audio, sr):
    cut = sosfiltfilt(butter(4, 4000, btype="highpass", fs=sr, output="sos"), audio)
    target = Path("audio/listening") / f"{name}_highpass.wav"
    sf.write(ROOT / target, cut, sr, subtype="PCM_16")
    return f"../{target}"


def playback(tracks, clips):
    public = []
    for arm, clip in clips.items():
        track = tracks[arm]
        sr = track["sr"]
        entry = {
            "id": arm, "src": f"../{clip['path']}",
            "highpass": export_highpass(arm, track["audio"], sr),
            "start": round(track["offset"], 6), "gain": clip["gain"], "truth": clip["truth"],
        }
        previews = []
        for preview in clip.get("pitch_previews", []):
            path = Path(preview["path"])
            audio, rate = sf.read(ROOT / path, dtype="float64")
            if rate != sr or audio.shape != track["audio"].shape or not np.isfinite(audio).all():
                raise ValueError(f"Pitch preview must match the original clip's format and length: {path}")
            previews.append({
                "semitones": preview["semitones"], "src": f"../{path.as_posix()}",
                "highpass": export_highpass(path.stem, audio, rate),
            })
        if previews:
            entry["pitchPreviews"] = previews
        public.append(entry)
    page = ROOT / "web/index.html"
    opening = '<script type="application/json" id="classroom-clips">'
    before, rest = page.read_text(encoding="utf-8").split(opening, 1)
    _, after = rest.split("</script>", 1)
    manifest = json.dumps(public, indent=2, ensure_ascii=False)
    page.write_text(f"{before}{opening}\n{manifest}\n</script>{after}", encoding="utf-8")


def main():
    spec = json.loads((ROOT / COMPARISON).read_text(encoding="utf-8"))
    clips = spec["clips"]
    wild = spec["b_to_album_clock"]
    b_start_on_s = wild["slope"] * clips["B"]["start_s"] + wild["offset_s"] - clips["S"]["start_s"]
    tracks = {arm: analyze(ROOT / clip["path"], b_start_on_s if arm == "B" else 0)
              for arm, clip in clips.items()}
    grid = comparison_grid(tracks)
    f0 = {arm: nearest(track, "f0", grid) for arm, track in tracks.items()}
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 9,
                         "axes.grid": True, "grid.alpha": .22, "svg.fonttype": "none", "svg.hashsalt": "layerstrip"})
    figures = ROOT / "figures"
    plot_pitch(figures / "layer_pitch.svg", grid, f0)
    gaps = plot_timing(figures / "layer_timing.svg", tracks, spec["timing_zoom_s"])
    common, spectral = plot_spectrum(figures / "layer_timbre.svg", grid, tracks, f0)
    (ROOT / "audio/listening").mkdir(exist_ok=True)
    playback(tracks, clips)
    output = {
        "b_excerpt_offset_on_s_clock_s": round(b_start_on_s, 6),
        "time_interval_on_s_clock_s": [round(grid[0], 2), round(grid[-1], 2)],
        "praat_frame_ms": 10, "pitch": pitch_measurements(f0), "timing_zoom_s": spec["timing_zoom_s"],
        "timing_zoom_unvoiced_candidates": gaps, "spectrum_common_voiced_frames": common,
        "spectrum": spectral,
    }
    (ROOT / "results/classroom_layers.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
