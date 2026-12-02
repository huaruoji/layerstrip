# Roadmap

Deadline: **2026-12-03, 23:59** (Canvas). Presentation the same day, 10 minutes max.
Design: two layers — wild field (Bilibili) + controlled lab (see docs/plan-v2.md).

## 12-02 sprint

| # | Task | Owner | Slot | Status |
|---|---|---|---|---|
| 1 | Cut S / B 14 s excerpts, timestamps recorded | Yunuo | 09:30 | done |
| 2 | Prepare training and holdout splits from voice/ | Yunuo | 10:00 | done |
| 3 | Arm Y, So-VITS-SVC conversion of the S vocal | Yunuo | 10:30 | 14 s dry vocal, S/Y plot and metrics ready |
| 4 | Arm C: Optional text-to-music comparison | Yunuo | 11:30 | outside the current S/B/Y set |
| 5 | Playback level matching and 4 kHz high-pass variants | Yunuo | 12:00 | ready |
| 6 | F0, candidate gap waveforms and spectrum figures | Yunuo | 14:00 | ready |
| 7 | Offline S/B/Y switching, 4 kHz demo and blind vote | Yunuo | 15:00 | ready, with CSV summary script |
| 8 | Single PDF, cover letter, results and AI declaration | team | 19:00 | draft ready, responses and signature pending |
| 9 | Slides (8 pages) + 2 min screen recording of the page | team | 20:30 | PPTX and PDF ready, screen recording pending |
| 10 | Rehearse to 9 min 30 s; send slides to TA Wenqi | team | 22:00 | open |

## 12-03

| # | Task | Owner | Slot | Status |
|---|---|---|---|---|
| 11 | Classroom audio check, offline copy of the page | team | before class | open |
| 12 | Present, run the blind test | team | class | open |
| 13 | Self-check links and media in an incognito window, submit on Canvas | team | before 23:59 | open |

## Blocking items

- **Arm A (optional)**: the lead sings the same 12 s phrase. Without it the project still holds
  (arms S / B / Y / C), but hearing a human body sing the phrase makes the blind test sharper.
- **Teammate GitHub handles** for collaborator invites.

## Decision log

- **2026-12-01** — Scope cut: the perception test is the spine, measurement is the evidence.
- **2026-12-01** — Training dropped: voice/ is 6.3 min, below the floor for so-vits (>=10 min);
  the HPC free partition caps jobs at 30 min. Zero-shot conversion instead.
- **2026-12-02** — Two layers merged (docs/plan-v2.md). Wild-field alignment is real (F0 r = 0.70
  at a sharp 1.5 s peak), so the controlled lab exists to remove confounds, not to replace a
  failed comparison.
- **2026-12-02** — Local W7900 pilot completed for arm Y using So-VITS-SVC 4.1. The course
  excerpt uses checkpoint 300. See [Y arm notes](docs/own-voice-svc.md).
