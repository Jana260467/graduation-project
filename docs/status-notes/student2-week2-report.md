# Student 2 — Week 2 implementation report (Speech recognition and grading)

Branch `feature/student2-week2`, based on `main` at `c7a7921`. Prepared 13 Dec 2026, before Week 2 (10–14 Jan 2027).

**Real-world status: no speaker has been recorded, nothing has been approved or signed, and nothing has been uploaded to
MinIO.** Everything below that needs people, approvals or the x86 server is prepared and marked as such.
All test audio is synthetic (tones generated inside the tests) and is never presented as a recording.

## 1. What I found in Week 1

| Component | Finding |
|---|---|
| `models/speech/smoke_test.py` | Works for the 3-clip test. **Crashed** on a clip with an empty reference (`wer()` raises), on a missing or unreadable WAV, and on zero-length audio (division by zero in RTF). Only CPU int8. No CSV, no per-clip error counts, no record of the normalisation used |
| `models/speech/make_test_clip.py`, tests | 3 tests, all passing |
| `eval/harness/text_norm.py` | Correct (checked character by character), but not configurable |
| `eval/harness/run.py` | **Crashed** (`ValueError: no non-empty reference`) on a valid contract #6 export whose reference texts are empty |
| `docs/recording-protocol.md` | v0 draft; file names, storage and content differ from the Week 2 guide (§"What changed" in v0.2) |
| `docs/consent-form.md` | Ready for the DPO; retention date and contact blank |
| Contracts #2 and #6 | Valid examples. The schemas accept several wrong records (scores above max, any criterion ID, totals that don't add up). They reject two shapes the Week 1 guide example used (`low_agreement`, per-criterion confidence). See the review notes |
| Week 2 needs not in Week 1 | Recording tool, quality checker, MinIO upload, recording script, metadata rules, session log, requirements v1 |

## 2–4. What I changed and created

**New files**

| File | Purpose |
|---|---|
| `models/speech/speech_common.py` | Shared naming, metadata and script rules; Git guard; UTF-8 console for Windows |
| `models/speech/check_recordings.py` | Audio + metadata quality checker (16 checks), JSON/CSV reports |
| `models/speech/record_session.py` | Guided recording session (14 steps) |
| `models/speech/upload_minio.py` | Verified, non-overwriting upload to `speech-raw` |
| `models/speech/build_recording_script.py` | Builds the recording script from the question bank |
| `models/speech/recording-script-v0.json`, `.md` | 23-turn script, about 9.5 min of speech |
| `models/speech/tests/conftest.py`, `test_check_recordings.py`, `test_record_session.py`, `test_upload_minio.py`, `test_speech_eval_week2.py` | 54 new tests |
| `docs/requirements-v1.md` | Workshop draft: every decision PROPOSED or OPEN, signature table PENDING |
| `docs/speech/README.md`, `metadata.example.csv`, `recording-log-week2.md`, `remaining-20-speakers-plan.md` | Workflow, template (rehearsal rows only), log (0 of 10 recorded), plan |
| `docs/contracts/student2-review-notes.md` | Field-by-field review of contracts #2 and #6, with tested probes |
| `docs/status-notes/student2-week2-report.md` | This report |

**Improved files**

| File | Change |
|---|---|
| `models/speech/smoke_test.py` | Per-clip S/D/I, missing references, error isolation, CSV, `--device auto` (CUDA → CPU int8), configurable normalisation, optional hypotheses only outside Git. Week 1 functions and CLI kept |
| `eval/harness/text_norm.py` | `NormConfig`: every step can be switched off; defaults identical to Week 1; regexes written with `\u` escapes; `drop_unclear_marks()` |
| `eval/harness/run.py` | WER is `null` instead of a crash when references are empty (only this guard changed) |
| `docs/recording-protocol.md` | v0.2 (all 13 sections required by the brief; approvals PENDING) |
| `models/speech/README.md` | Rewritten for the Week 2 tools |
| `requirements.txt` | + `numpy` (the audio checks; needed by CI) |
| `requirements-speech.txt` | + `sounddevice`, `minio` |
| `.gitignore` | + speech folders, session files, hypotheses, reports, secrets (`*.key`, `*.pem`, `**/secrets/`) |

Not changed:
- the six contract schemas (proposals only, waiting for the TL);
- other students' folders;
- CI workflow (Student 4 may add `scripts/week2` later).

## 5. Bugs fixed

1. `smoke_test.py` crashed on a clip with an empty reference. Now `status = no_reference`; the clip is excluded from WER.
2. `smoke_test.py` stopped on a missing or unreadable WAV, or an ASR exception. Now `status = error` with the reason, and the run continues.
3. `smoke_test.py` divided by zero on zero-length audio. RTF is now `null`.
4. `eval/harness/run.py` crashed on empty reference transcripts. WER is now `null` (test: `test_harness_does_not_crash_on_empty_references`).

## 6–7. Tests executed and results

Run on Linux, Python 3.13, in this environment, on 13 Dec 2026:

| Command | Result |
|---|---|
| `pytest` (whole repository) | **93 passed** (39 from Week 1 + 54 new) |
| `pytest models/speech` | 57 passed |
| `python contracts/validate.py` | 6/6 valid (schemas untouched) |
| `bash scripts/check_all.sh` | passed |
| `pyflakes models/speech eval/harness` | clean |
| Coverage, `models/speech` + `eval/harness` | **91%** (checker 91%, uploader 92%, recorder 86%, WER 86%, normalisation 100%) |
| End-to-end CLI on synthetic audio (23 turns, one clipped) | checker: 22 PASS, 1 FAIL → session FAIL; upload dry run: 22 would upload, 1 refused |

What the tests cover:
- valid files;
- wrong rate, channels and bit depth;
- non-WAV, missing, empty and truncated files;
- silence, clipping, quiet audio and short turns;
- invalid names and folder mismatch;
- duplicate content, missing turns and partial sessions;
- invalid and missing metadata;
- reports and exit codes, and that no audio is modified;
- the consent gate, the DPO gate and the Git refusal;
- re-record, skip, pause/resume without duplicate metadata, rehearsal mode, no overwrite;
- missing sounddevice and clean interrupt;
- upload: PASS-only, dedupe, conflict, retry, verification failure, public or missing bucket, changed file, dry run, secrets from files;
- normalisation switches, S/D/I counts, corpus WER weighting, missing references, ASR failure, CSV output;
- CUDA → CPU fallback;
- the script is built verbatim from the question bank and covers all 7 learning outcomes.

**Not tested here, and why:**
- A real faster-whisper transcription: the package installs, but the model download from Hugging Face is blocked in this environment. Run it on Spark 2 or a laptop.
- A real microphone: PortAudio is not available here. The recorder was tested with a fake recorder.
- A real MinIO server: tested with a fake client.
- Windows: not run on Windows. The code uses only cross-platform calls (`pathlib`, `os.replace`, `wave`, `input`) and forces UTF-8 console output. Run `pytest models/speech` on a Windows laptop once.
- Spark / GPU: not tested. The CUDA path is tested only with a fake model.

## 8–12. How to run each tool

```bash
pip install -r requirements.txt -r requirements-speech.txt

# rebuild the recording script (after the question bank changes)
python models/speech/build_recording_script.py

# record a real speaker (only after the DPO approval and the signed consent)
python models/speech/record_session.py --out /data/speech/raw --operator OP-1 \
    --dpo-approval-ref "<DPO ref>" --room quiet --microphone headset
python models/speech/record_session.py --out /data/speech/raw --resume /data/speech/raw/sessions/<RS-...>.json

# validate recordings
python models/speech/check_recordings.py --input /data/speech/raw --output /data/speech/reports
python models/speech/check_recordings.py --input /data/speech/raw/spk-007 --metadata /data/speech/raw/metadata.csv --allow-partial

# WER
python models/speech/smoke_test.py --clips /data/speech/eval-set --device auto \
    --out eval/results/speech-week2.json --csv eval/results/speech-week2.csv

# upload to MinIO (credentials from Student 4, endpoint from Student 3)
export MINIO_ENDPOINT=<x86>:9000 MINIO_SECURE=false \
       MINIO_ACCESS_KEY_FILE=<secret file> MINIO_SECRET_KEY_FILE=<secret file>
python models/speech/upload_minio.py --input /data/speech/raw --report /data/speech/reports/recording-check.json --dry-run
python models/speech/upload_minio.py --input /data/speech/raw --report /data/speech/reports/recording-check.json --output /data/speech/reports
```

**Recording a real speaker, step by step:**
1. Check that the DPO approval reference exists and that the consent form is signed.
2. Run `record_session.py`. It asks for the consent confirmation and reference, then the dialect, age band and gender. It never asks for a name.
3. It runs the microphone check, then the 23 turns: Enter starts, Enter stops, then **k** keeps or **r** re-records. **s** skips, **p** pauses, **q** quits.
4. At the end it writes `metadata.csv` rows, checks the folder and prints the summary with the turns to re-record.

## 13. Needs the DPO

- Approval of recording protocol v0.2 and the consent form, with an approval reference.
- The retention date and the withdrawal contact on the consent form.
- Whether the approval also covers speakers 11–30 (Weeks 3–4).
- The consent and AI-disclosure text for exam candidates (the DPO's own Week 2 deliverable; filed by Student 4).

## 14. Needs the tech lead

- Review of protocol v0.2 (Week 1 carry-over 12a).
- Decisions on proposals G1–G6, E1–E4 and S1 (`docs/contracts/student2-review-notes.md`), and the contract numbering.
- Workshop decisions and signatures for requirements v1 (with the sponsor and both leads).
- Confirmation of the quality thresholds after the first five sessions.
- Review of this branch's pull request (it touches `eval/harness/`, shared with Student 1).

## 15. Needs real participants or the real system

- 10 consenting speakers (5 on Tuesday, 5 on Wednesday) plus 4 reserves.
- Rooms, a USB headset microphone and a laptop with PortAudio.
- MinIO `speech-raw` with the speech role (Student 3) and the speech-role credentials (Student 4).
- A faster-whisper large-v3 model on Spark 2 for WER.
- Hand reference transcripts (Week 3).

## 16. Remaining blockers

| Blocker | Owner | Effect |
|---|---|---|
| DPO approval reference | DPO | `record_session.py` refuses to record without it |
| Signed consents | Participants | No recording |
| MinIO endpoint, bucket policy, credentials | Students 3 and 4 | Upload not possible; dry run works |
| Workshop decisions | TL, experts, sponsor | Requirements stay PROPOSED |
| TL decisions on contract proposals | TL | Schemas unchanged |
| Pull request | Repository owner | Branch is local; this environment could not push to GitHub |

## 17. The whole Student 2 workflow

```bash
# once
pip install -r requirements.txt -r requirements-speech.txt
pytest models/speech eval
python models/speech/record_session.py --out /data/speech/rehearsal --rehearsal --operator OP-1     # own voice

# each speaker (Tue 12, Wed 13 Jan)
python models/speech/record_session.py --out /data/speech/raw --operator OP-1 --dpo-approval-ref "<ref>" \
    --room quiet --microphone headset

# end of each day
python models/speech/check_recordings.py --input /data/speech/raw --output /data/speech/reports --allow-partial
python models/speech/upload_minio.py --input /data/speech/raw --report /data/speech/reports/recording-check.json \
    --output /data/speech/reports
#   then update docs/speech/recording-log-week2.md (pseudonyms, counts, statuses)

# Thursday 14 Jan
python models/speech/check_recordings.py --input /data/speech/raw --output /data/speech/reports   # final, strict
#   update docs/speech/remaining-20-speakers-plan.md; requirements-v1 signatures; this report's checklist
```

## Final checklist

| Deliverable | Status |
|---|---|
| Audio validation tool (`check_recordings.py`) + tests | DONE AND TESTED |
| Speech evaluation / WER (`smoke_test.py`) + mock tests | DONE AND TESTED (real model run: BLOCKED – REQUIRES REAL-WORLD ACTION, model download on Spark 2) |
| Configurable Arabic normalisation | DONE AND TESTED |
| Recording tool (`record_session.py`) with fake-recorder tests | DONE AND TESTED (real microphone: BLOCKED – REQUIRES REAL-WORLD ACTION) |
| Recording script (23 turns, from the question bank) | DONE AND TESTED (question items await expert review) |
| MinIO upload (`upload_minio.py`) with mock tests | DONE AND TESTED (real upload: BLOCKED – REQUIRES REAL-WORLD ACTION, Students 3/4) |
| Metadata template and validation rules | DONE AND TESTED |
| Harness empty-reference bug fix | DONE AND TESTED (needs PR review) |
| Recording protocol v0.2 | IMPLEMENTED – AWAITING EXTERNAL APPROVAL (TL review, DPO approval) |
| Requirements v1 | IMPLEMENTED – AWAITING EXTERNAL APPROVAL (workshop, signatures) |
| Contract review notes and proposed changes | IMPLEMENTED – AWAITING EXTERNAL APPROVAL (TL) |
| 10 speakers recorded with consent | BLOCKED – REQUIRES REAL-WORLD ACTION |
| Validation and upload reports for real recordings | BLOCKED – REQUIRES REAL-WORLD ACTION |
| Session log completed | BLOCKED – REQUIRES REAL-WORLD ACTION (template ready, 0/10 recorded) |
| Plan for the remaining 20 speakers | IMPLEMENTED – AWAITING EXTERNAL APPROVAL (update from the real Week 2 log on Thu 14 Jan) |
