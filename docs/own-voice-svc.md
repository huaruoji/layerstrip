# Arm Y · the lead's voice on the source performance

Y is a local So-VITS-SVC 4.1 conversion of the exact 14-second [S vocal](../audio/clips/S_59_73.wav). The file name uses the team's 59–73 s window. Waveform matching put its start at 59.080 s on the local album copy. Y keeps the clip's length and uses S's extracted F0 as a conditioning signal with 0 semitones of transposition.

| Item | Setting |
| --- | --- |
| Team asset | [Y_59_73.wav](../audio/clips/Y_59_73.wav), 44.1 kHz mono PCM-24, 14.000 s |
| Target data | The lead's self-recorded singing in `voice/raw/`. Eight recordings yielded 68 training clips (335.8 s). Two complete recordings were held out, yielding six clips (25.9 s). |
| Model | So-VITS-SVC `4.1-Stable`, commit `730930d`, fine-tuned from the 44.1 kHz `G_0.pth` and `D_0.pth` initializers, speaker `own_voice` (ID 0) |
| Training | W7900, FP32, batch size 3, learning rate 0.0001, ContentVec 768 layer 12 ONNX, Praat F0 |
| Classroom checkpoint | `G_300.pth`, hop 512, Praat F0, 0 semitones, automatic F0 prediction disabled. Shallow diffusion, enhancement, clustering, and feature retrieval disabled. |

The full conversion, trained checkpoints, derived training data and detailed run logs are on the lead's workstation. The local generator and its paired `config.json` are under `svc-setup/so-vits-svc/logs/own-voice/` in the project workspace.

## Pitch preview

Select **Y · Voice conversion → Y pitch** in the [offline comparator](../web/index.html) to switch among the original pitch and versions lowered by 4 or 7 semitones at the same position in the phrase. The classroom figures and blind test use the original-pitch Y.

During inference, So-VITS-SVC multiplies the source F0 by `2 ** (semitones / 12)`. On the workstation, from `svc-setup/`, use the same checkpoint and change the signed integer passed to `--semitones`.

```sh
ROCR_VISIBLE_DEVICES=1 .venv/bin/python render_self_voice.py --step 300 --semitones=-4
```

Both previews use the same 14-second input and checkpoint. The mixes apply the same pitch shift to the backing. The measured shifts below are medians over 1,093 jointly voiced frames against the original Y. The best energy-envelope lag for both is 0 ms on a 10 ms grid.

| Requested shift | Measured shift | Files |
| --- | ---: | --- |
| −4 semitones | −399.6 cents | [Dry WAV](../audio/clips/Y_59_73_minus4.wav) · [Mixed MP3](../audio/listening/Y_minus4_mix.mp3) · [Quality check](../results/y_pitch_minus4.json) |
| −7 semitones | −699.4 cents | [Dry WAV](../audio/clips/Y_59_73_minus7.wav) · [Mixed MP3](../audio/listening/Y_minus7_mix.mp3) · [Quality check](../results/y_pitch_minus7.json) |

## Reproduce the S/Y measurement

Run from this repository's root after installing `requirements.txt`.

```sh
python analysis/pair_report.py \
  --a audio/clips/S_59_73.wav --a-start 0 --a-label 'S (source vocal)' \
  --b audio/clips/Y_59_73.wav --b-start 0 --b-label 'Y (So-VITS-SVC)' \
  --dur 14 --tag s_vs_y
```

The 16 kHz pair report gives F0 Pearson r = **0.789** over 1,073 jointly voiced frames and onset-strength correlation **0.820**, with a best lag of **0 ms** on a 32 ms onset grid. [Pair report](../results/s_vs_y.json) · [Aligned figure](../figures/s_vs_y_aligned.png)

The independent 44.1 kHz check gives a median absolute F0 error of **3.1 cents** over 1,063 jointly voiced frames and a log-energy envelope correlation of **0.931**. It uses a separate Praat configuration and a 10 ms grid. On the workstation, rerun it with `python ../svc-setup/check_self_voice.py audio/clips/S_59_73.wav audio/clips/Y_59_73.wav`. [Full-rate check](../results/s_vs_y_qc.json)

The dashed markers and the JSON field `breaths_s` denote unvoiced runs of at least 120 ms. Individual breath events require listening. The listening test records judgments of perceived identity and cues. The objective measurements describe pitch and timing.

## Classroom playback

Open [the offline comparator](../web/index.html). The labeled mode aligns S and Y by clip position. The blind mode uses three 14-second vocal excerpts (S, B and Y) in shuffled order. Browser playback gain attenuates S and B to match Y's measured −24.22 LUFS where the browser supports programmatic media volume. Analysis uses the original WAVs. The browser stores responses for the current session and exports a CSV on request.
