# Method notes

## Definitions

- **Onset alignment.** Onsets detected on the vocal stem (librosa `onset_detect`, backtrack
  off). Two takes are aligned by maximising normalised cross-correlation of onset-strength
  envelopes; we report the offset (ms) and the correlation at that lag.
- **Breath gaps.** Runs of unvoiced frames (Praat pitch, floor 75 Hz / ceiling 600 Hz)
  longer than 120 ms inside a sung phrase, reported as (position, duration) pairs.
- **F0 correlation.** Praat pitch contours resampled to 10 ms, octave-normalised,
  compared on frames voiced in both takes (Pearson r), reported before and after
  normalisation.
- **Timbre.** Spectral centroid, rolloff (85%), flatness, harmonic-to-noise ratio, and
  relative energy in the 4–8 kHz band, measured on voiced frames.

## Why these metrics

| Metric | Listenable claim |
|---|---|
| onset offset | "this phrase starts at the same instant" |
| breath gap positions | "the breaths are in the same places" |
| F0 correlation | "the melody is the same shape, note for note" |
| centroid / flatness | "the colour changed, the timing did not" |

## Known limits

- Bilibili audio is transcoded (~128 kbps AAC), so high-band measurements are relative.
  Compression itself is discussed as a modern generation loss.
- AI covers often transpose (male to female). F0 is reported before and after octave
  normalisation; non-octave transposition is reported separately.
- Small-N listening tests: report N and per-item counts, no strong inference.
