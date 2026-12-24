# Contracts v0 review — Monday 11 January 2027 (Week 2 guide, slide 8)

Tech lead and both leads read each contract aloud, field by field. Student 4 records every requested change in
[`CHANGELOG.md`](CHANGELOG.md) with who asked, why and the TL's decision. Version 1 is frozen in Week 3.
Risk rule (slide 15): if not finished by Monday noon, finish 1–3 now and 4–6 on Tuesday.

## Numbering

The guide and the repository number the contracts differently. **This review uses the guide's numbers**; the file
names do not change.

| Guide # | Contract | From → to | Repository file (repo #) | Answers for it | Prepared notes |
|---|---|---|---|---|---|
| 1 | Model endpoints | Team 2 → Team 1 | `model_endpoints.v0.schema.json` (#3) | Student 3 | `docs/contracts/model-endpoints-week2.md` |
| 2 | Turn decision | Team 1 → Team 2 | `turn_decision.v0.schema.json` (#1) | Student 1 | `docs/contracts/student1-review-notes-week2.md`, `proposals/` |
| 3 | Grade record | Team 1 → Team 2 | `grade_record.v0.schema.json` (#2) | Student 2 | `docs/contracts/student2-review-notes.md` (PR #29) |
| 4 | Question item | Team 1 → both | `question_item.v0.schema.json` (#4) | Student 1 | `student1-review-notes-week2.md`, `models/qgen/item_schema.v0.json` |
| 5 | Session record | Team 2 → Team 1 | `session_record.v0.schema.json` (#5) | Student 4 (DPO view) | this file, section 5 |
| 6 | Evaluation export | Team 2 → Team 1 | `eval_harness_input.v0.schema.json` (#6) | Student 2 | `student2-review-notes.md` (PR #29) |

## What to check on Monday (slide 8) and the proposals on the table

| # | Check on Monday | Proposals already prepared | Change? |
|---|---|---|---|
| 1 | Routes, model names, limits, time-outs per Spark | Routes `/health`, `/v1/models`, streamed `/v1/chat/completions`; 4096 context; time-outs after warm-up; one model at a time; Spark 2 not serving in Week 2 (CL-01 … CL-03) | [ ] |
| 2 | Actions ask / follow_up / close; validator; version | Map 8 v0 actions to 3 + `follow_up_kind`; add `validator {name, version, passed, errors}`; `policy_version`; bump to 0.2.0 (CL-04 … CL-07) | [ ] |
| 3 | Criteria, evidence quotes, confidence, flags | Criterion ID pattern C1–C4; ≥1 evidence quote or `no_answer`; per-criterion confidence; weighted score; flag naming; examiner decision field (CL-08 … CL-13) | [ ] |
| 4 | Fields agreed with experts; ID format | Add blueprint cell, follow-ups, rubric criteria, source page + verbatim quote, author kind, SME-only approval; ID format and level scale (Bloom 1–6 vs guide's 1–4) for the TL (CL-14 … CL-16) | [ ] |
| 5 | What is stored, for how long; DPO view | See section 5: `retention_until` needs the DPO's retention answer; audio only as on-site reference; pseudonymous student ref (CL-17, CL-18) | [ ] |
| 6 | One session per file; harness input | Same-session check for grades; transcript turn check; optional double transcription; per-criterion expert grades; speech test set stays outside contract 6 (CL-19 … CL-22) | [ ] |

## 5. Session record — questions for the DPO view

| Field | v0 | Question | Who answers |
|---|---|---|---|
| `student_ref` | `STU-` + 12 hex characters | Who holds the key from pseudonym to student, and where? | DPO |
| `consent` | consent reference | Does it also need the AI-disclosure version the student saw? | DPO |
| audio | on-site reference only, never the audio | Confirm audio never leaves the x86 / MinIO store | DPO, IT |
| `retention_until` | date | Retention for exam audio, transcripts and grades (data inventory asks the same) | DPO |
| versions | model, policy, ASR versions | Enough to trace every grade to its model and prompt? | TL |

## Record of the session

| Item | Value |
|---|---|
| Date, start and end time | |
| Present | TL, Team 1 lead (Student 1), Team 2 lead (Student 3); Students 2 and 4 |
| Contracts finished Monday | 1 2 3 4 5 6 |
| Moved to Tuesday | |
| Changes logged | CL-__ to CL-__ |
