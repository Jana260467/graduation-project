# Speech smoke test (Student 2, Wed 6 Jan on Spark 2 — exit item 10)

Transcribes the 3 consented test clips with **faster-whisper large-v3 on the CPU (int8)** and prints WER and duration per clip.

```bash
pip install -r requirements.txt -r requirements-speech.txt
# clips + metadata.csv (file,speaker_ref,reference) live ON SITE, e.g. /data/speech/week1 — never in Git
python models/speech/smoke_test.py --clips /data/speech/week1 --out eval/results/speech-smoke-spark2.json
```
Output: a table `clip | audio_s | proc_s | RTF | WER`, the overall WER, and the `asr_version` string for contract #5.
Only scores are saved (no transcripts), so the results file can go into Git.

Rehearse on a laptop before the clips exist: `python models/speech/make_test_clip.py` (creates a silent clip in
`.local-clips/`, git-ignored), then run with `--clips .local-clips --model tiny`.
Expect a high first WER on Egyptian Arabic (≈59% for Whisper large-v3 on the leaderboard's Egyptian set): it is a baseline.
