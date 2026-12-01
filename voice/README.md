# voice/ — the lead's own recordings

Ten phone recordings of **Yunuo Wang's own voice**, 2026-10-04 to 2026-12-01.
Recorded by the subject, used for this course project only. The repo is private; these
files are not published anywhere.

| file | duration (s) | RMS | silent frames |
|---|---|---|---|
| 2026-10-04_0146.m4a | 59.9 | 0.037 | 9% |
| 2026-10-18_2333.m4a | 77.7 | 0.044 | 7% |
| 2026-10-27_1401.m4a | 18.8 | 0.048 | 21% |
| 2026-11-09_0022.m4a | 15.7 | 0.026 | 26% |
| 2026-11-16_1433.m4a | 14.6 | 0.042 | 15% |
| 2026-11-25_2324.m4a | 65.3 | 0.032 | 11% |
| 2026-11-28_0142.m4a | 30.7 | 0.034 | 13% |
| 2026-11-28_1643.m4a | 21.4 | 0.056 | 15% |
| 2026-12-01_2237.m4a | 34.8 | 0.05 | 13% |
| 2026-12-01_2246.m4a | 39.1 | 0.067 | 9% |
| **total** | **378.0 s = 6.3 min** | | |

Levels: RMS 0.026-0.067, mostly singing with 7-26 % silence. No reverb, no processing.

## What this dataset is good for

**Zero-shot voice conversion.** Tools that take a 1-30 s reference (Seed-VC, OpenVoice)
have far more than they need: any 20-30 s excerpt works as the timbre reference.

## What it is NOT good for

**Training an RVC or so-vits-svc model.** Those want 10-50 min of clean, dry, in-tune
singing (so-vits 4.0: 100+ clips of 4-8 s). 6.3 min is below the floor, a model trained on it
would be worse than the zero-shot path, and it would burn GPU hours we do not have. If we
ever want to train, record 15-20 more minutes of sustained singing in one key range, then
slice with audio-slicer to 4-8 s clips at 44.1 kHz.

## Consent and limits

- The voice belongs to the lead, who uploaded it for this project.
- No third-party training services; local or HPC inference only.
- Do not publish derivative audio that imitates a third party.

## Naming

Files were renamed to YYYY-MM-DD_HHMM.m4a; the originals carried Chinese-dated names that
break in most tools. Decode with analysis/audio_io.py.
