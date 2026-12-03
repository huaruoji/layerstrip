# layerstrip — Splitting Voice from Performance in East Asian AI Covers

Course project for **UCUG2603 East Asian Popular Music** (HKUST(GZ), 2026-27 Fall).
Final Project, 25% of the grade. Presentation 3 December 2026.

Team: **Yunuo Wang, Siming Huang**.

## Start here

| What | Where |
|---|---|
| **Interactive deck** (click any of the ten clips) | <https://huaruoji.github.io/ucug2603-layerstrip/deck/> |
| **Submission PDF** (report, references, AI log, deck appendix) | attached to the Canvas submission |
| **Static deck PDF** | deck/deck-v4.pdf |
| **Every number quoted below** | results/*.json |
| **Measurement code** | analysis/*.py |

## The question

**When AI Stefanie Sun sings Jay Chou's *Hair Like Snow*, which parts of the singing still belong to Jay Chou, which parts belong to her, and which parts belong to the machine?**

We answer it with three arms and one measurement per layer.

## Three arms

| Arm | Material | What it isolates |
|---|---|---|
| **B** | Bilibili AI Stefanie Sun covering *Hair Like Snow* (BV1yv4y1H7wz, 3.84M views) | performance mismatch across singers |
| **Yu Jian** | Bilibili AI Stefanie Sun covering her own 2003 vocal (BV1hL411Y7Uq, 292K views) | the model alone, since song, singer and take are identical |
| **Y** | our own So-VITS model, trained on 6.3 minutes of a male teammate's voice, fed Jay Chou's dry vocal | a white box we can transpose and re-measure |

## What we found

1. **The cover is a patchwork.** Its vocal locks onto Jay Chou's 2005 album take (r = 0.87) while the uploader pairs it with a remade backing at the same 117.2 BPM. It is a cut edit, 100.1 s shorter than the original.
2. **Pitch and timing are inherited, not re-performed.** Our model Y tracks Jay Chou's pitch curve within 3 cents (r = 0.938); the wild cover sits a constant 210 ± 10 cents above the source across 11 windows, a fixed software setting rather than a musical choice.
3. **The machine’s stable signature is steadier pitch, not darker timbre.** On the identical-performance Yu Jian pair, frame-to-frame pitch jitter drops 12.1% (p = 0.003) and 32.3% in our clean model Y (p = 0.006), while brightness and harmonic-to-noise ratio show no significant change (p = 0.068).
4. **Out-of-range conversion breaks the timbre.** Training data sits mostly below 226 Hz while the chorus centres near 251 Hz; shifting the model down 4 and 7 semitones returns F0 to the training range and moves the first vowel formant from 383 Hz to 351 Hz, closer to the speaker's own 270-290 Hz.

## Repository layout

```
deck/            final nine-screen HTML presentation, static PDF, Sources drawer, vote page
audio/raw/       the full takes used for analysis (short excerpts only, never redistributed)
audio/deck/      the ten clips embedded in the presentation, all at -20 dBFS RMS
voice/           the teammate's own recordings used to train arm Y
analysis/        measurement scripts (pitch, timing, timbre, jitter, range)
results/         every number quoted above, as JSON
figures/         figures used in the presentation and the report
docs/            method notes, findings, the AI tool log, and the spoken script
web/             the interactive comparator used during the talk
```

## Key documents

- `docs/ai-ness-revised.md` — the paired statistical result that replaced our first hypothesis
- `docs/selfcover-comparison.md` — the three-way comparison and why brightness is inconclusive
- `docs/pitch-shift-analysis.md` — evidence that the -4/-7 clips are model transpositions, not audio pitch shifts
- `docs/ai-tool-log.md` — every AI tool used, by whom, and for what
- `presentation/final/SCRIPT-v5.md` — the spoken script, 862 words, about 7 min 50 s of speech

## Audio and data policy

Short excerpts only, with track and timestamps cited in the report. The repository is private; full takes are never redistributed. AI-generated audio used in the project is declared in the tool log.

## AI declaration

We did knowingly use generative AI tools in preparing this project. So-VITS-SVC produced arm Y, and language models helped with code, measurement review and slide scaffolding. All analysis decisions, measurements and final wording were checked by the team. Full detail in `docs/ai-tool-log.md`.

## Reproducing the measurements

Python 3.11 with numpy, scipy, librosa, parselmouth, matplotlib (see requirements.txt).
Audio is decoded through imageio-ffmpeg in analysis/audio_io.py.

    python analysis/compare.py           # alignment and transposition, arm B
    python analysis/selfcover_paired.py  # paired jitter and glide test, Yu Jian
    python analysis/y_pitch_check.py     # pitch fidelity and range, arm Y
    python analysis/deck_figures.py      # the four figures in the deck and the report

Each script writes JSON into results/, so the outputs can be checked without the audio.
The full takes are not redistributed. The ten excerpts in audio/deck/ are the ones the
deck plays, normalised to -20 dBFS RMS.

## Copyright and fair use

This repository is coursework for UCUG2603 at HKUST(GZ). It contains ten excerpts of
8 to 12 seconds, normalised, for classroom criticism and analysis. No full commercial
recording is redistributed, and the long working takes stay outside version control.
Album sleeves and photographs appear as small credited thumbnails for the same purpose.

## Scope and limitations

The tools are off the shelf. Demucs separates the stems, parselmouth and librosa measure
them, So-VITS-SVC provides a small white-box probe. That probe is 6.3 minutes of one male
voice trained for 300 steps, so its sharper smoothing and its break in the upper range
describe the edge of a low-resource shortcut, not the behaviour of a commercial model.
Fourteen and twelve paired windows on single songs are an exploratory sample. The claim
we do make is narrow and replicated across two different models. Pitch micro-jitter falls
when a performance is passed through conversion, while brightness and harmonic-to-noise
ratio do not change significantly.
