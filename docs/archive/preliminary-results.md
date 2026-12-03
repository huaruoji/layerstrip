> **Working note, superseded.** This file records an earlier stage of the project.
> Conclusions in it were later contradicted by the paired tests in
> results/selfcover_paired.json and are discussed as such in the final report.

# Preliminary results — 2026-12-01 (v2, vocal stems)

All measurements below are on **demucs vocal stems**, not on the mix. Figure:
`figures/s60_b59.5_aligned.png` (S 60–72 s vs B 59.5–71.5 s, B shifted −2.1 st).

## Headline

For a 12 s window, the AI cover's **F0 trajectory tracks the source performance**
(r = 0.70 at zero offset, rising to 0.75 at a **half-second-shifted** position), and the
match is **sharp in time**: r drops from 0.75 at 59.5 s to 0.29 at 61.0 s and 0.08 at
57.5 s. A generic melodic similarity would not produce a 1.5 s-wide peak.

Two consequences:

1. The AI cover is **time-locked to the original performance** in this region, i.e. it
   re-voices the same sung phrase rather than re-singing the song from scratch.
2. The AI voice sits **about +2.1 semitones above the source** (median F0 273.4 Hz →
   ~308 Hz after undoing the shift). Not an octave: earlier assumptions about "male→female
   octave transposition" are wrong for this clip.

## How the peak was validated (and one false peak rejected)

A 95-position scan of the source window against the whole AI cover gives

| statistic | value |
|---|---|
| median r (usable positions) | −0.03 |
| 90th percentile | 0.31 |
| **max (usable)** | **0.70 at B 59.5–60.0 s** |
| rejected "max" | 0.93 at B 10 s — only **63 compared frames**, B voiced 7 % (instrumental intro) |

The 0.93 match was rejected by requiring ≥300 overlapping voiced frames and ≥25 % voiced
frames. This is the third "high score, no evidence" trap caught before it reached the
report (the others: onset-envelope alignment, chroma matching).

Note on transposition: Pearson r is scale-invariant, so sweeping semitone shifts does not
change r — it only changes the reported median. The +2.1 st figure comes from the median
ratio, not from maximising r.

## Second-order observations (not yet conclusions)

- **Breath gaps in the aligned window**: 6 in S at 0.72/3.61/6.08/9.36/10.18/11.08 s; 6 in
  B at 2.64/3.37/5.94/8.90/10.04/10.92 s. Five of six are within 0.45 s, but **not**
  coincident, and B's sit systematically earlier. Either the conversion shifts phrase
  edges, or the unvoiced-run detector fires at different places. Needs an energy-valley
  detector before any claim.
- **Onset envelopes** still do not align (env r = 0.29, lag 224 ms). The F0 layer aligns;
  the transient layer does not. That is itself interesting and must be measured properly.
- **Tracker octave errors** are visible (dips to ~100 Hz in the figure). A continuity
  filter (median filter on log-F0, reject jumps > 6 st) is needed before the final numbers.

## Cross-check: ASR

faster-whisper (small, int8, CPU) on the two vocal stems, same 14 s window:

| take | transcription |
|---|---|
| S (original) | 我自己已表爱了解 / 自恋你花生的蝶 / 你发入谁情没 |
| B (AI cover) | 我只许一条暗了解 / 只能你画手那点 / 你翻水清杯 |

Both correspond to the same lyric (「我只取一瓢爱了解 / 只恋你化身的蝶 / 你发如雪 凄美了离别」,
album timing [01:00]–[01:12]), i.e. **same words, same moment**. This confirms the alignment but
does not by itself prove copying — a human cover would sing the same words too. The copying
evidence remains the F0 trajectory and the timing lock.

## Where the 100 s went

The cover is 201.1 s against 301.0 s while sharing the same tempo and being time-locked at
60 s. That implies sections were cut. Mapping the whole file with the same F0 scan (12 s
windows every 5 s) will produce a piecewise alignment showing which sections were removed —
a good figure for the report and direct evidence of an edit, not a re-performance.

## Next

1. Continuity-filtered F0, re-run the scan to confirm the 0.70/0.75 peak survives cleaning.
2. Piecewise alignment across the whole track (find the cut points).
3. Onset and breath coincidence with a proper detector.
4. Port the three numbers into one figure and one table for the report.
