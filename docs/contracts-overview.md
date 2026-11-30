# Contracts v0 – overview for the Tuesday contracts session

Six interface contracts. Each is a JSON Schema (draft 2020-12) + one example in `contracts/`.
`python contracts/validate.py` checks every example; CI runs it on every PR. Changes go through the tech lead.

```
 student speech ──► ASR ──► session record (#5) ◄── turn decision (#1) ◄── interviewer LLM ◄── question item (#4)
                              │                                              ▲
                              ├──► grading council ──► grade record (#2)      │ every model call goes through
                              │                                              model endpoints (#3)
                              └──► export ──► eval harness input (#6) ──► harness results
```

| # | Contract | Owner | Key fields | Design choices to approve |
|---|---|---|---|---|
| 1 | Turn decision | Student 1 | `action` (one of 8), `utterance`, `item_id`, `bloom_level`, `reason`, `model` | One action and one question per turn (lesson from the voice-AI paper); `reason` is never spoken |
| 2 | Grade record | Student 2 | `criteria[]` with `score`, `evidence_quotes[]`, `confidence`, `flags`, `council` | Every score quotes the student; council members and deliberation rounds kept; `human_review` slot |
| 3 | Model endpoints | Student 3 | `service`, `spark`, `base_url`, `served_model_name`, `limits` | Callers use the stable `service` name, not an address; limits are part of the contract; filled automatically by `write_endpoints.py` |
| 4 | Question item | Student 1 | `item_id`, `outcome`, `bloom_level`, `question.ar`, `expected_answer_points[]`, `source_passage`, `item_version`, `status` | **Item ID format `<COURSE>-LO<nn>-B<bloom>-<nnnn>`** (e.g. AI201-LO03-B4-0009); weights of answer points sum to 1; items start as `draft` |
| 5 | Session record | Student 4 | `session_id`, `student_ref` (pseudonym), `consent`, `versions.asr_version`, `turns[]`, `retention_until` | No names in records (`STU-` + 12 hex); audio only as an on-site `audio_ref`; versions of every model kept |
| 6 | Eval harness input | Student 2 | `session` (a full #5), `grades[]` (#2), `references.transcripts`, `references.expert_grades` | One session export per file; reuses #5 and #2 by `$ref`, so they cannot drift apart |

**ID formats:** session `SES-YYYYMMDD-XXXXXX` · grade `GRD-<session part>-nn` · export `EXP-YYYYMMDD-XXXXXX` · student `STU-<12 hex>`.

**Approval record:**
| # | Approved by tech lead on | Changes requested |
|---|---|---|
| 1 | ____ | ____ |
| 2 | ____ | ____ |
| 3 | ____ | ____ |
| 4 | ____ | ____ |
| 5 | ____ | ____ |
| 6 | ____ | ____ |
