# Week 1 item 10 — live demo for the Sunday review (10 January 2027, about 3 minutes)

Shows that the Week 1 microphone problem is fixed and that the first WER exists. Operator's own voice only.

| Step | Command (recording laptop, project folder, virtual environment active) | What to show |
|---|---|---|
| 1 | `python models/speech/mic_check.py --list-devices` | Device table: the WASAPI microphone refuses 16 kHz, the tool uses 48 kHz → 16 kHz; one device marked *recommended* |
| 2 | `python models/speech/mic_check.py --device 9` (or the headset's number) | Countdown, 5 s check, verdict OK/LOW with peak in dBFS |
| 3 | open `eval/results/speech-smoke-week1.json` | WER 0.2143 on 3 clips, `clips_failed: 0`, ASR version faster-whisper-large-v3 |

What to say:

1. Week 1 failed twice: the device refused 16 kHz (−9997 crash) and the laptop microphone was too quiet (peak −25 dBFS, WER 100%).
2. Fix: capture at the device's own rate and resample; the check blocks quiet input and explains what to change; no digital gain.
3. Result on 21 Dec: peaks −13 to −18 dBFS, **WER 21.4%** on 3 read clips (28 words) with large-v3 on CPU.
4. Limits: one speaker, laptop microphone, script text as reference. The real WER is on the 30-speaker test set from Week 3.

If the laptop's device numbers changed, step 1 shows the new one. If the demo cannot run, show the JSON file and section 2.4 of the team report.
