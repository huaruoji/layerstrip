# Audio sources and pitfalls (local notes)

The private repository includes the team reference takes and classroom excerpts. This
file records where each take came from and what went wrong while obtaining it, so the
numbers in the report can be reproduced.

## Takes

| id | source | duration | note |
|---|---|---|---|
| s_source | https://www.bilibili.com/video/BV1isUwB9EaF | 301.0 s | Jay Chou, *Fa Ru Xue*, 111 kbps AAC (format 30232) |
| a_human | https://www.bilibili.com/video/BV1Em411m7Sh | 299.2 s | Priscilla Chan, *Qian Qian Que Ge*, 220 kbps |
| b_ai_sunyanzi | https://www.bilibili.com/video/BV1yv4y1H7wz | 201.1 s | AI Sun Yanzi, *Fa Ru Xue* cover, 205 kbps |

All three decode to 16 kHz mono for analysis; the report cites excerpts with timestamps.

The controlled Y excerpt is a 14-second voice conversion of `audio/clips/S_59_73.wav`.
See the [Y arm notes](own-voice-svc.md) for its target recordings, method and checks.

## Pitfalls found on 2026-12-01

1. **Silent audio streams.** On some Bilibili "Hi-Res" uploads the `bestaudio` selection
   returns a 34 kbps stream that decodes to digital silence (peak 0.001). The first
   *Fa Ru Xue* candidate (BV1Hz421Q7vQ) was unusable. Always check RMS after fetching.
2. **Premium formats are hidden.** `yt-dlp -F` reports missing 1080P/4K formats without
   cookies; the available 30232 AAC is enough for this analysis.
3. **Bilibili search endpoint is blocked** (`bilisearch:` → HTTP 412). Resolve candidate
   URLs through a web search and download the video URL directly.
4. **Full mixes are not vocal stems.** Pitch tracking on a mix reports spurious unvoiced
   runs (hundreds of "breaths"). Run `demucs` on short excerpts before measuring breath
   gaps, or measure only inside hand-picked phrases.
5. **Different arrangements, different lengths.** The AI cover runs 201 s against a 301 s
   original, so absolute timestamps do not correspond. Excerpts must be chosen by musical
   phrase, not by clock time.
