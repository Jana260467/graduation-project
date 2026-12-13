# Speech test set — workflow and metadata (Student 2)

The rules are in [`docs/recording-protocol.md`](../recording-protocol.md) (v0.2). This page shows how to run the tools.
Nothing in this folder is participant data. Recordings, consent forms, `metadata.csv` and session files stay on site.

| File | What it is |
|---|---|
| [`metadata.example.csv`](metadata.example.csv) | Template with the 21 columns. The rows are **example rehearsal rows** (`spk-000`), not participants |
| [`recording-log-week2.md`](recording-log-week2.md) | Session log for the 10 Week 2 speakers (pseudonyms only) |
| [`remaining-20-speakers-plan.md`](remaining-20-speakers-plan.md) | Plan for speakers 11–30 (Weeks 3–4) |

## Tools (all in `models/speech/`)

| Tool | Does | Runs on |
|---|---|---|
| `record_session.py` | Guided 23-turn session: consent gate, pseudonymous ID, device, microphone check, one WAV per turn, pause/resume, metadata, check, summary | Recording laptop (Windows or Linux) with a USB microphone |
| `check_recordings.py` | Read-only quality check of files and metadata; PASS/WARN/FAIL per file and per session; JSON + CSV report | Any machine |
| `upload_minio.py` | Uploads only checked PASS files to MinIO `speech-raw`; verifies; never overwrites; upload report | A machine that can reach the x86 server |
| `smoke_test.py` | faster-whisper transcription + WER (jiwer) per clip, JSON + CSV | Spark 2 (CPU int8) or any machine |
| `build_recording_script.py` | Rebuilds `recording-script-v0.json` / `.md` from the AI201 question bank | Any machine |

## One recording day

```bash
pip install -r requirements.txt -r requirements-speech.txt     # once, on the recording laptop

# 0. once per laptop: rehearse with your own voice (spk-000; never a participant)
python models/speech/record_session.py --out /data/speech/rehearsal --rehearsal --operator OP-1

# 1. each speaker (only after the signed consent; the tool asks for its reference)
python models/speech/record_session.py --out /data/speech/raw --operator OP-1 \
    --dpo-approval-ref "<DPO approval reference>" --room quiet --microphone headset
#    paused or interrupted?  ... --resume /data/speech/raw/sessions/RS-20270112-007-01.json

# 2. end of the day: check everything
python models/speech/check_recordings.py --input /data/speech/raw --output /data/speech/reports

# 3. upload the files that passed (dry run first)
export MINIO_ENDPOINT=<x86-server>:9000 MINIO_SECURE=false
export MINIO_ACCESS_KEY_FILE=/etc/ai-examiner/secrets/speech_access MINIO_SECRET_KEY_FILE=/etc/ai-examiner/secrets/speech_secret
python models/speech/upload_minio.py --input /data/speech/raw --report /data/speech/reports/recording-check.json --dry-run
python models/speech/upload_minio.py --input /data/speech/raw --report /data/speech/reports/recording-check.json --output /data/speech/reports

# 4. update docs/speech/recording-log-week2.md (counts, statuses, issues; pseudonyms only)
```

On Windows use `set NAME=value` (cmd) or `$env:NAME="value"` (PowerShell) instead of `export`.

## Metadata columns

| Column | Required | Allowed values |
|---|---|---|
| file | yes | `spk-NNN/spk-NNN_tNN.wav` |
| speaker_id | yes | `spk-NNN` (`spk-000` = rehearsal only) |
| session_id | yes | `RS-YYYYMMDD-NNN-NN` |
| recording_date | yes | `YYYY-MM-DD` |
| session_no | yes | 1, 2, ... |
| turn | yes | `tNN`, must match the file name |
| item_id | no | AI201 question item ID, empty for free talk |
| style | yes | read · spontaneous · free |
| room | yes | quiet · realistic |
| microphone | yes | headset · laptop |
| dialect | yes | cairo · delta · upper_egypt · other |
| age_band | yes | 18-24 · 25-34 · 35-49 · 50+ · undisclosed |
| gender | yes | F · M · undisclosed |
| consent_ref | yes | `CONSENT-YYYY-NNNN` |
| duration_s | yes | seconds (0 for a skipped turn) |
| validation_status | yes | PASS · WARN · FAIL · NOT_CHECKED |
| recording_status | yes | recorded · skipped · rehearsal |
| rerecord_required | yes | yes · no |
| operator | yes | `OP-N` |
| notes | no | short; no names |
| reference | no | hand transcript (Week 3) |
