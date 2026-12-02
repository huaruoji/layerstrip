# layerstrip — Who breathes in an AI cover?

Course project for **UCUG2603 East Asian Popular Music** (HKUST(GZ), 2026-27 Fall).
Final Project, 25% of the grade. Presentation: 3 December 2026.

## The question

**When "AI Sun Yanzi" sings Jay Chou's *Fa Ru Xue*, whose breath is in the phrase?**

Human covers can make a new recording of a shared composition. Voice conversion can
reuse the phrasing and pitch trajectory of a specific recording while changing how
the voice sounds. We test how closely the timing and pitch survive on one Bilibili
cover and a controlled conversion with a known source. The blind test asks which
identity and cue the listener reports.

## Why it is a course project, not a music-tech demo

- **W07** — in East Asian pop the cover is not a copy; it is how songs travelled and often
  where authorship happened. This project studies the newest cover format.
- **W04** — generation loss: each cassette dub loses a layer. A voice model does the
  opposite: it converges to the average and *adds* a body that never breathed.
- **W10** — nobody performed Asianness; a clock did, and the audience supplied the rest.
  Same mechanism, one layer down: nobody sings here; a timbre does.
- **W04 discussion prompt** — *A song can be banned. Can a sound be?* Since 2023 the
  answer has been institutionalised: synthetic sound is labelled, and a voice is a
  personality right (Beijing Internet Court, 23 April 2024).

## Method

The classroom set uses three 14-second vocal excerpts, with B representing online
circulation and Y a controlled conversion of the same S excerpt.

| Arm | Object | Body time (breaths, timing) | Timbre | Role |
|---|---|---|---|---|
| S | Jay Chou, *Fa Ru Xue* | Jay Chou | Jay Chou | baseline |
| B | AI Sun Yanzi (Bilibili BV1yv4y1H7wz) | Studio match in two windows | Labeled AI Sun Yanzi | wild field |
| Y | So-VITS-SVC conversion of the same 14-second S vocal | **Jay Chou** (source conditioning) | Model fine-tuned on the lead's recordings | controlled arm |

The two longer Bilibili windows align to different parts of the studio recording. The
fixed-axis pYIN correlations are **0.888** and **0.791** on MIDI pitch. On the classroom
excerpt, the median B–S pitch shift is **+2.01 semitones**, while Y differs from S by a
median absolute **3.0 cents**. [Long windows](results/source_windows.json) ·
[Classroom metrics](results/classroom_layers.json) · [2007 live candidate comparison](docs/live-2007.md)

The 1989 Cantonese/Mandarin covers of *Yuuyake no Uta* remain as the **historical chapter**
(W07), not as a measured arm: a different song cannot be compared acoustically (r = 0.017).

| Layer | Classroom figure |
|---|---|
| Timing | [Waveforms and candidate unvoiced gaps on the source clock](figures/layer_timing.svg) |
| Pitch | [Fixed-axis F0 contours](figures/layer_pitch.svg) |
| Timbre | [4–8 kHz power share, spectral flatness and harmonicity](figures/layer_timbre.svg) |

## Listen and compare

Open [web/index.html](web/index.html) from a local checkout. Switch S/B/Y on the
same source clock, toggle the 4 kHz high-pass, or open the three figures. Select Y to
switch among the original pitch and previews lowered by 4 or 7 semitones. The separate blind
mode shuffles the three original excerpts, reveals their labels after the final
answer and exports an anonymous session CSV. Keep the audio, figures and web folders
together. [Classroom runbook](docs/classroom-runbook.md)

The [Y arm notes](docs/own-voice-svc.md) record the source excerpt, model settings and
how to regenerate the S/Y plot and metrics from the WAVs in this repository.

## Repository map

```
analysis/     feature extraction and comparison
  strip.py    one audio file -> timing / pitch / timbre features (JSON)
  compare.py  two files -> alignment, F0 correlation, figure
web/          single-file listening comparator and blind-test form
docs/         proposal, method notes, division of labour, AI tool log
figures/      generated figures (committed)
audio/        private team reference takes and classroom excerpts
scripts/      helper scripts (audio fetch, export)
```

## Reproduce and prepare the submission

```sh
uv venv -p 3.11 .venv
. .venv/bin/activate
uv pip install -r requirements.txt
python analysis/classroom_report.py
# After collecting complete listening sessions
python scripts/summarize_listening.py out/listening/*.csv --out out/listening-summary.json
# With Pandoc and Google Chrome installed
bash scripts/build_report.sh
```

[report.ipynb](report.ipynb) reruns the classroom analysis from the packaged WAVs.
The [PDF draft](docs/report-draft.pdf) and [its Markdown source](docs/report-draft.md)
include the three figures and references. The authors' submission details, signed
declaration and actual listening counts are still pending.

The eight-slide classroom deck is available as an [editable PPTX](slides/ucug2603-layerstrip-deck.pptx) and [a PDF preview](slides/ucug2603-layerstrip-deck.pdf). The PPTX includes speaker notes. The classroom audio is played from the offline comparator.

## Data policy

This repository is **private** and holds both code and audio. Audio is included so the team
can work from the same files:

- `audio/raw/` — the three full takes (source, human reference, AI cover), as fetched
- `audio/clips/` — the 14-second S, B and Y classroom excerpts, including the S/Y control
- `work/` — regenerable derived audio (demucs stems, ~140 MB), **not** committed

`data/manifest.json` records track, version, timestamps and source URL for each take.
Short excerpts are used for analysis and classroom demonstration only, with timestamps
cited in the submitted report. AI-generated audio in the project is declared in
`docs/ai-tool-log.md`.

Full tracks are not redistributed outside the team; the repo stays private for that reason.
Access for the course instructor/TA is granted by invite on request.

## AI use

Generative tools are used as instruments and as analysis helpers. Every use is recorded
in ```docs/ai-tool-log.md```. Submitted text is written by the team.

## Team

- Yunuo Wang (lead) — measurement pipeline, web comparator, analysis
- (teammates to be added)

## Status

See ```ROADMAP.md```. Work in progress; figures and results appear as they land.
