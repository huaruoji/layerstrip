# Preliminary results — 2026-12-01

Status: pipeline runs end to end. **Two real findings, three invalid measurements.**
Everything below is on the full mix; vocal stems are the next step.

## Takes

| id | duration | tempo | detected key | onsets/s |
|---|---|---|---|---|
| S — Jay Chou, *Fa Ru Xue* | 301.0 s | **117.2 BPM** | F# | 3.41 |
| A — Priscilla Chan, *Qian Qian Que Ge* | 299.2 s | 133.9 BPM | G# | 3.11 |
| B — AI Sun Yanzi, *Fa Ru Xue* | 201.1 s | **117.2 BPM** | G# | 3.18 |

## Findings

1. **S and B share the same tempo to a tenth of a BPM (117.2).** The AI cover is built on
   the same song at the same tempo; it is not an independently re-recorded arrangement.
   This is the first evidence that the AI voice is grafted onto a backing derived from the
   same performance tradition, not invented from scratch.
2. **B is 100.1 s shorter than S.** The cover is a cut edit, so absolute timestamps do not
   correspond between the two; any comparison must be phrase-local.

## Measurements that must NOT be reported

| Attempt | Output | Why it is invalid |
|---|---|---|
| Pitch on the mix | median F0 **305 Hz** for a male vocal | tracker locks onto harmonics/instruments; not the voice |
| Breath runs on the mix | S 343, A 331, B 141 | percussion gaps counted as breaths |
| Onset-envelope alignment | S↔B lag 0.67 s, r 0.64–0.70 | repetitive 4/4: every window matches somewhere |
| Chroma local matching | best cos 0.756–0.798 at scattered positions (118 s, 7 s, 234 s, 108 s …) | chroma is nearly constant across this repertoire |
| S↔A | r 0.017, lag −29 s | different song, language, arrangement — the question is ill-posed |

The last three are the same failure: **correlation without discrimination**. Uniformly high
scores with inconsistent positions mean the metric measures "sounds like a pop song", not
"is the same phrase". Reporting them would be the exact error the course warns about — a
good story driving out weak evidence.

## What this changes in the plan

- The hook must be answered **phrase by phrase on vocal stems**, not by global alignment.
- The AI cover's backing is same-tempo but re-edited; we therefore compare **the vocal
  layer only**, and state that the backing identity is unresolved until stems are compared.
- Vocal separation (`demucs --two-stems=vocals`) is now the critical path. Fallback if it
  fails on CPU: ask the team member to sing the phrase a cappella (L0 sample), which gives
  a clean vocal by construction.
