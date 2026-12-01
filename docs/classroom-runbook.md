# Classroom runbook

Open [the comparator](../web/index.html) on the presentation laptop. Keep the `web/`, `audio/` and `figures/` directories together. Confirm the laptop uses the room speakers and check all three clips before attendees arrive.

| Time | What to do |
| --- | --- |
| 0:00–0:35 | Play the phrase in S and B with the synchronized switch. Ask who produced the phrasing. Keep the labels off the projected screen if the audience is about to vote. |
| 0:35–1:35 | Describe the 1989 Cantonese adaptations, the 2023 Bilibili clip and the court's recognizability standard. |
| 1:35–4:00 | Show pitch, timing and timbre. In the timing view call the shaded regions candidate unvoiced gaps. |
| 4:00–5:50 | Run the 3-clip blind test on listeners' devices. Each clip is 14 seconds. Ask for perceived identity and the cue they used. |
| 5:50–7:45 | Show the S/Y comparison and 4 kHz high-pass switch. Explain what the known input lets us attribute to the model. |
| 7:45–9:40 | Discuss how transferring a performance differs from recording a new one. Share the repository reference and the three empirical findings. |

## Listening data

For the main dataset, start each attendee in **Start blind test** before any playback of these clips. Run those sessions before class or before the opening hook. Keep responses from the live demonstration separate when the audience has already heard the clips. Keep one export per person, separated from contact details. The export holds clip order, choices, the source label revealed after the last question and an anonymous session ID. Use the browser's normal volume on the same device for all clips. When sharing the HTML, use the private course workflow for the accompanying audio.

Save exports to an ignored `out/listening/` directory. The same session exported twice counts once.

```sh
python scripts/summarize_listening.py out/listening/*.csv --out out/listening-summary.json
```

Report the number of complete sessions, the count per perceived identity and cue for each clip, and the 95% Wilson intervals. The response categories describe what listeners perceived. B and Y are synthesized voices, and neither has a single human performer label that can be scored as correct. Report a convenience sample as a classroom sample. Collect pilot responses separately if the pilot used different clips or playback settings.

For the submission, insert the real counts in the PDF and complete the cover letter and declaration. `report.ipynb` reruns the acoustic analysis with the packaged excerpts.
