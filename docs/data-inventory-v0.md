# Data inventory v0 (Student 4 with both teams → DPO, exit item 7)

**Version:** v0 · **Shared with the DPO on:** ____ · **DPO answers received:** ____

Principles: collect the minimum, pseudonymise, store on site, **no audio or personal data in Git**, delete at the end of retention.

| # | Data type | Example / fields | Why we need it | Where it is stored | Who can access | Retention | Personal data? |
|---|---|---|---|---|---|---|---|
| 1 | **Exam audio recordings** | WAV per student turn | Speech recognition; re-checking disputed grades | On-site storage on Spark 2 `/data/audio` (encrypted disk), backup to IT target | Team 1 speech owner, examiners for disputes | Until grades are final + appeal period (proposed 6 months), then deleted | **Yes** (voice) |
| 2 | **Speech test-set recordings** (30 speakers) | WAV + metadata.csv | Measure WER (recording protocol) | `/data/speech/testset-v0` on site | Student 2, tech lead | End of project, then deleted (unless separate consent for research) | **Yes** (voice) |
| 3 | **Consent forms** | Signed forms | Legal basis for recording | Locked cabinet / restricted on-site folder | DPO-approved owner | As required by university policy | **Yes** (name, signature) |
| 4 | **Transcripts and session records** (contract #5) | Text of turns, timings, versions, `student_ref` | Grading, evaluation, debugging | Database on site; pseudonymised exports for evaluation (contract #6) | Project team | Same as #1 for identifiable; pseudonymised exports to project end | **Yes** (pseudonymised) |
| 5 | **Grade records** (contract #2) | Scores, evidence quotes, flags | Give feedback/grades; measure agreement with examiners | Database on site; course grade goes to the official system by the examiner | Examiners, course lead | University grade-retention policy | **Yes** (pseudonymised) |
| 6 | **Student identity key** | Student number ↔ `student_ref` | Return grades to the right student | Separate on-site file, owner only | DPO-approved owner | Deleted after grades are final | **Yes** |
| 7 | **Course content and question bank** | Lecture notes, items (contract #4), rubrics | Generate and ground questions | **Git** (public within the team) | Team | Permanent | No |

Also kept, not personal: model weights (`/data/models`), system logs without transcript text (30 days), harness results (Git).

## Questions for the DPO
1. Is consent the right legal basis for exam audio, given the oral exam is part of the course grade? Is a human-only alternative required?
2. Is 6 months the right retention for exam audio? Do grade appeals need longer?
3. Is pseudonymisation with a separate key enough for evaluation exports (#4) to be used by the whole team?
4. May speech test-set audio be kept after the project for research with separate consent?
5. Which backup target is approved, and does it need encryption at rest?
6. Do any of these data leave the university network? (Plan: **no** — all models run on our Sparks.)
