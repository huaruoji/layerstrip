# layerstrip — Who breathes in an AI cover?

Course project for **UCUG2603 East Asian Popular Music** (HKUST(GZ), 2026-27 Fall).
Final Project, 25% of the grade. Presentation: 3 December 2026.

## The question

**When "AI Sun Yanzi" sings Jay Chou's *Fa Ru Xue*, whose breath is in the phrase?**

An AI cover built with voice conversion is not an ordinary cover. A human cover replaces
the *performer* (new words, new phrasing, new body) and keeps the composition. Voice
conversion keeps the *source performance* (pitch curve, timing, breath positions) and
replaces only the *timbre*. So the breath in the AI cover does not belong to the singer
whose voice you hear — and it does not belong to the uploader either.

We test this with three layers of measurement (timing / pitch / timbre) plus a blind
listening test on the audience.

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

Four arms, three measurement layers, in two settings: a **wild field** (Bilibili, real
circulation) and a **controlled lab** (same phrase, one variable at a time).

| Arm | Object | Body time (breaths, timing) | Timbre | Role |
|---|---|---|---|---|
| S | Jay Chou, *Fa Ru Xue* | Jay Chou | Jay Chou | baseline |
| B | AI Sun Yanzi (Bilibili BV1yv4y1H7wz, 3.85M views) | **Jay Chou** | Sun Yanzi model | wild field |
| Y | So-VITS-SVC conversion of the same 14-second S vocal | **Jay Chou** (source conditioning) | Model fine-tuned on the lead's recordings | controlled arm |
| C | Suno re-render of the same phrase | Suno | Suno | end-to-end generation |

The wild field already aligns: F0 correlation peaks sharply at **r = 0.70** for a 12 s window
(B 59.5–71.5 s against S 60–72 s), with B about **+2.1 semitones** above the source. The
controlled lab (arm Y) asks the causal question — if the body time is Jay's and the timbre is
the lead's, who is the singer the listener hears?

The 1989 Cantonese/Mandarin covers of *Yuuyake no Uta* remain as the **historical chapter**
(W07), not as a measured arm: a different song cannot be compared acoustically (r = 0.017).

| Layer | Measured with | Expected |
|---|---|---|
| Timing | onset alignment, breath-gap positions and durations | A diverges from S; B matches S |
| Pitch | F0 contour correlation after octave normalisation, vibrato rate/depth | A low; B high |
| Timbre | spectral envelope, HNR, 4–8 kHz energy, spectral flatness | B shifts here and only here |

All measurements run on short excerpts (8–20 s) and are reported with timestamps.

## Listen and compare

Open [web/index.html](web/index.html) from a local checkout. The page switches between S
and Y at the same playback position and shows their aligned pitch and waveform plot.
The blind test randomizes the three S, B and Y excerpts, reveals their identities at the
end and exports responses to CSV. Keep the `audio/`, `figures/` and `web/` folders together.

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

## How to run

```
uv venv -p 3.11 .venv
uv pip install -r requirements.txt
python analysis/strip.py --input audio/raw/example.wav --out out/example.json
python analysis/compare.py --a audio/raw/s.wav --b audio/raw/b.wav --out figures/s_vs_b.png
```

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
