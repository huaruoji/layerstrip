# Roadmap

Deadline: **2026-12-03, 23:59** (Canvas). Presentation the same day, 10 minutes max.

| # | Task | Owner | Due | Status |
|---|---|---|---|---|
| 1 | Choose excerpts and timestamps (S / A / B) | Yunuo | 12-01 | **needs a human ear** |
| 2 | Audio fetch + manifest, local only | Yunuo | 12-01 | **done** (3 takes, see docs/audio-sources.md) |
| 3 | `strip.py` timing layer (onsets, breath gaps) | Yunuo | 12-01 | **done**, needs vocal stems |
| 4 | `compare.py` alignment + F0 correlation | Yunuo | 12-02 | open |
| 5 | Timbre layer (envelope, HNR, 4–8 kHz) | Yunuo | 12-02 | open |
| 6 | Record own voice, one phrase (L0 sample) | Yunuo | 12-01 | open |
| 7 | Web comparator + blind-test form | Yunuo | 12-02 | open |
| 8 | Blind test: 5-person pilot, then class | team | 12-02 | open |
| 9 | Report (single PDF: cover letter + links + credits) | team | 12-02 | open |
| 10 | Slides (8 pages) to TA Wenqi | team | 12-02 | open |
| 11 | Present + submit on Canvas | team | 12-03 | open |

## Decision log

- **2026-12-01** — Scope cut: the perception test is the spine, measurement is the evidence.
  Suno arm (C) optional. Voice-conversion training dropped: the HPC debug partition gives a
  free A40 for 30 minutes, enough to infer, not to train.
