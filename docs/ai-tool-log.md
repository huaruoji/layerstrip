# AI tool log

Course policy: generative tools are permitted anywhere, including as instruments, but every
submission carries a tool log, and AI audio must be declared.

Declaration sentence for the submitted PDF:

> I/we did knowingly use generative AI tools in preparing this project.

| Date | Tool + URL | Used by | What for | Why | Output kept? |
|---|---|---|---|---|---|
| 2026-11-29 | DeepSeek Harness (agent) | Yunuo | literature check, tool feasibility, pipeline scaffolding | speed up setup and citation checks | no text reused verbatim |
| 2026-12-02 | [So-VITS-SVC 4.1](https://github.com/svc-develop-team/so-vits-svc/tree/4.1-Stable) | Yunuo | Locally fine-tuned on the lead's own recordings and converted the 14 s S vocal | Create the Y arm with the same source performance | `audio/clips/Y_59_73.wav` |
| 2026-12-02 | [So-VITS-SVC 4.1](https://github.com/svc-develop-team/so-vits-svc/tree/4.1-Stable) | Yunuo | Rendered the same 14 s S vocal four and seven semitones lower via F0 conditioning | Compare pitches with the same source and target speaker | [−4 WAV](../audio/clips/Y_59_73_minus4.wav), [−7 WAV](../audio/clips/Y_59_73_minus7.wav) |
| 2026-12-02 | OpenAI Codex | Yunuo | Local training setup, audio quality checks, and repository integration | Make the Y arm playable and its analysis reproducible | Scripts, generated comparison, and web integration |
| 2026-12-02 | OpenAI Codex | Project team | Drafted the measurement write-up, PDF and classroom exercise from project data | Prepare reproducible course materials | Draft for team review and final editing |
