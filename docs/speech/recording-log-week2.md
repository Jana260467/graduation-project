# Speech recording log — Week 2 (10 of 30 speakers)

**Status on 24 Dec 2026: NO PARTICIPANT HAS BEEN RECORDED.** All 10 slots are planned, not recorded. Operator rehearsal done on 21 Dec 2026 (below).
Pseudonyms only. Names, phone numbers and consent forms are kept on site by the DPO-approved owner, never here.

## Preconditions

| Precondition | Owner | Status |
|---|---|---|
| Recording protocol v0.2 reviewed by the tech lead | Tech lead | PENDING |
| DPO approval of the protocol and consent form (approval reference) | DPO | PENDING — request ready: `docs/requests/dpo-request-week2.md` |
| Retention date and withdrawal contact filled on the consent form | DPO | PENDING |
| MinIO bucket `speech-raw` with the speech-role policy | Student 3 | PENDING |
| Speech-role credentials for the upload | Student 4 | PENDING — request ready: `docs/requests/speech-key-request.md` |
| Room booked (quiet + realistic), headset microphone, laptop with `requirements-speech.txt` | Student 2 | PENDING |
| Operator rehearsal with `--rehearsal` passed the check | Student 2 | **DONE 21 Dec 2026** (laptop microphone, 3 clips OK/WARN, no FAIL; first WER 21.4%, `eval/results/speech-smoke-week1.json`) |
| 5 + 2 speakers booked for Tuesday, 5 + 2 for Wednesday | Student 2 | PENDING — call ready: `docs/speech/volunteer-call.md` |

## Slots

Fill a row only from the tool's session summary (`sessions/RS-*.summary.json`) and the check report.
"Recorded" means the summary exists; "Checked" means `check_recordings.py` ran; "Uploaded" means the upload report shows it.

| Slot | Day | Time | Speaker | Dialect / age band / gender (target) | Session ID | Recorded | Turns | Check (PASS/WARN/FAIL) | Uploaded | Re-record | Issues |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Tue 12 Jan | `[__]` | spk-001 | cairo / 18-24 / F | | NO | 0/23 | — | — | — | |
| 2 | Tue 12 Jan | `[__]` | spk-002 | delta / 18-24 / M | | NO | 0/23 | — | — | — | |
| 3 | Tue 12 Jan | `[__]` | spk-003 | upper_egypt / 18-24 / F | | NO | 0/23 | — | — | — | |
| 4 | Tue 12 Jan | `[__]` | spk-004 | cairo / 25-34 / M | | NO | 0/23 | — | — | — | |
| 5 | Tue 12 Jan | `[__]` | spk-005 | delta / 25-34 / F | | NO | 0/23 | — | — | — | |
| R1 | Tue 12 Jan | reserve | (assigned on the day) | any | | NO | — | — | — | — | |
| R2 | Tue 12 Jan | reserve | (assigned on the day) | any | | NO | — | — | — | — | |
| 6 | Wed 13 Jan | `[__]` | spk-006 | upper_egypt / 18-24 / M | | NO | 0/23 | — | — | — | |
| 7 | Wed 13 Jan | `[__]` | spk-007 | cairo / 18-24 / M | | NO | 0/23 | — | — | — | |
| 8 | Wed 13 Jan | `[__]` | spk-008 | delta / 18-24 / F | | NO | 0/23 | — | — | — | |
| 9 | Wed 13 Jan | `[__]` | spk-009 | upper_egypt / 25-34 / F | | NO | 0/23 | — | — | — | |
| 10 | Wed 13 Jan | `[__]` | spk-010 | other / 35-49 / M | | NO | 0/23 | — | — | — | |
| R3 | Wed 13 Jan | reserve | (assigned on the day) | any | | NO | — | — | — | — | |
| R4 | Wed 13 Jan | reserve | (assigned on the day) | any | | NO | — | — | — | — | |

The dialect, age and gender column is the **booking target** for balance (5 F / 5 M; Cairo 3, Delta 3, Upper Egypt 3, other 1),
not information about a real person. Replace it with the speaker's own answers in the tool. If a reserve replaces a
slot, the reserve gets the next free pseudonym and the replaced slot is marked "did not attend".

## Daily totals

| Day | Booked | Recorded | Turns PASS | WARN | FAIL | Speech (min) | Uploaded files | Notes |
|---|---|---|---|---|---|---|---|---|
| Tue 12 Jan | 5 + 2 | 0 | | | | | | |
| Wed 13 Jan | 5 + 2 | 0 | | | | | | |
| **Week 2** | 10 + 4 | **0** | | | | | | |

## Issues and decisions

| Date | Issue | Decision | By |
|---|---|---|---|
| | | | |
