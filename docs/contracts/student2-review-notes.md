# Contract review notes — Student 2 (Grade record and Evaluation export)

For the Monday 11 January 2027 contracts review (TL + both leads; Student 2 answers for these two contracts).
Prepared 13 Dec 2026 on branch `feature/student2-week2`.

**Tech lead approval status: PENDING for every proposal below. The schema files have NOT been changed.**
Approved changes go in `docs/contracts/CHANGELOG.md` (Student 4) and then into the schemas by a pull request.

| Contract | File | Guide number (Week 2 slide 8) | Repo number |
|---|---|---|---|
| Grade record | `contracts/grade_record.v0.schema.json` | 3 | 2 |
| Evaluation export | `contracts/eval_harness_input.v0.schema.json` | 6 | 6 |

Monday's check (guide slide 8):
- Grade record: "Criteria, evidence quotes, confidence, flags".
- Evaluation export: "One session per file; harness input".

## How this review was done

1. Read each schema field by field against:
   - the Week 1 guide example (slide 12 grade record);
   - the Week 2 guide;
   - `course/AI201/rubric.json`;
   - the harness (`eval/harness/run.py`, `loader.py`).
2. **Probed the schemas with modified copies of the official examples** using `contracts/validate.py`. Results:

| Probe (one change to the official example) | Schema result | Should be |
|---|---|---|
| Grade: criterion score 9 with max_score 4 | accepted | rejected (or caught by a cross-field check) |
| Grade: criterion_id `"anything"` | accepted | rejected: must be a rubric criterion (C1–C4) |
| Grade: scope `item` with item_id `null` | accepted | rejected |
| Grade: total 99 while the criteria sum to 13 | accepted | rejected (or caught by a cross-field check) |
| Grade: a score with no evidence quote | accepted | rejected or flagged (rubric rule 2: "every score must quote") |
| Grade: flag `low_agreement` (Week 1 guide example) | **rejected** | decide one name (see G4) |
| Grade: per-criterion `confidence` (Week 1 guide example) | **rejected** | decide (see G3) |
| Grade: `human_review` null | accepted | allowed only before the examiner's decision (see G6) |
| Export: `references: {}` | accepted | allowed for a pilot export, but the harness must handle it |
| Export: a grade from another session | accepted | rejected by a harness check |
| Export: empty reference text | accepted | allowed, but it **crashed the harness**: fixed (H1) |
| Export: reference for a turn that does not exist | accepted | caught by a harness check |
| Export: expert grade with item_id `"not-an-item"` | accepted | rejected: use the item ID pattern |

## Grade record — field by field

| Field | Current | Finding | Proposal | Reason |
|---|---|---|---|---|
| contract, version | `grade_record`, `0.1.0` | OK | bump to `0.2.0` after approved changes | versioning rule |
| grade_id | `GRD-YYYYMMDD-XXXXXX-nn` | OK | — | — |
| session_id | `SES-…` pattern | OK; matches contract #5 | — | — |
| scope | item / session | OK | require `item_id` when scope = item (`if/then`) | an item grade without an item cannot be compared with expert grades |
| item_id | nullable, item pattern | see scope | — | — |
| rubric_id | free string | no version or pattern | pattern `^[A-Z0-9]+-ORAL-RUBRIC-v[0-9]+$` | trace a grade to the rubric version |
| criteria[].criterion_id | free string | accepts anything | pattern `^C[0-9]{1,2}$` | rubric uses C1–C4 (Week 2 slide 7: C1–C[__]) |
| criteria[].score / max_score | numbers | score can exceed max; scale not fixed | `max_score` const 4 if the workshop confirms 0–4; score ≤ max checked by `validate.py` (JSON Schema can't compare fields) | requirements-v1 R6 |
| criteria[].evidence_quotes | array, may be empty | rubric rule 2 says every score quotes the student | `minItems: 1`, **or** keep empty only together with flag `no_answer` | **G1**: the guide's check is "evidence quotes" |
| criteria[].confidence | absent | Week 1 guide example has per-criterion confidence; our schema only has a grade-level one | add optional `confidence` 0–1 per criterion | **G3**: low agreement is usually on one criterion |
| total | score / max_score | example total 13/16 is the **unweighted** sum, but the rubric has weights 40/30/20/10 | add `weighted_score` (0–1) **or** document that `total` is unweighted and weights are applied downstream | **G2**: otherwise two teams compute different marks |
| confidence | 0–1, required | OK | keep | — |
| flags | enum of 7 | guide example uses `low_agreement`; we have `council_disagreement` | keep `council_disagreement`, document the mapping in CHANGELOG (or rename) | **G4** |
| flags (speech) | `low_asr_confidence` | OK (rubric rule 3) | add `asr_version` to the grade record or rely on the session record | trace which recogniser produced the words quoted |
| council | version + members | no prompt version per member | add optional `prompt_version` per member | **G5**: traceability ("every record carries a version") |
| human_review | optional object | the requirements make the examiner's mark final; the record does not say whether the examiner accepted or changed the AI grade | add `decision` (accepted / changed / rejected) and `final_criteria` (optional); required before a grade is released | **G6**: requirements-v1 R7 |
| graded_at | date-time | OK | — | — |

## Evaluation export (eval harness input) — field by field

| Field | Current | Finding | Proposal | Reason |
|---|---|---|---|---|
| One session per file | `session` is one `$ref` to contract #5 | OK: matches "one session export per file" | — | guide check |
| export_id | `EXP-…` | OK | — | — |
| split | dev / test / pilot | OK | — | — |
| session | `$ref` session_record | OK; reuses #5 so formats cannot drift | — | — |
| grades | array of `$ref` grade_record | grades from **another** session are accepted | harness/validator check: every `grades[].session_id` = `session.session_id` | **E1** |
| references | object, nothing required | OK for pilot exports; WER needs transcripts | keep optional, but the harness must not crash (fixed, H1) | — |
| references.transcripts[] | turn_index + text + transcriber | no check that turn_index is a student turn in the session; empty text allowed | harness check: turn_index exists and is a student turn; allow empty text (= unclear/no speech) | **E2** |
| transcripts: double transcription | absent | protocol: 10% transcribed twice to measure agreement | optional `second_text` + `second_transcriber` | **E3**: recording protocol §8 |
| transcripts: normalisation | absent | WER depends on normalisation | the harness records `normalisation` in its results (done for the speech tool) | reproducibility |
| references.expert_grades[] | expert_ref, item_id, score, max_score | item_id has no pattern; only a total, no per-criterion scores | item ID pattern; optional `criteria` (criterion_id, score) and `rubric_id` | **E4**: per-criterion agreement (QWK) in calibration (Weeks 8–13) |

### Not covered by contract #6: the speech test set

The Week 2 recordings are **not exam sessions**. They have no session record, no grades and no examiner turns, so they do
not fit contract #6. The test set uses its own manifest (`metadata.csv`, columns in `docs/speech/README.md`), and
`models/speech/smoke_test.py` reads that manifest directly. **Proposal S1:** record this in the CHANGELOG as a
deliberate decision, so nobody tries to wrap test-set clips in fake session records.

## Bug found and fixed in the harness (within Student 2's WER scope)

**H1.** `eval/harness/run.py` crashed (`ValueError: no non-empty reference`) on a valid contract #6 export whose
reference texts are all empty.
- **Fix:** WER is now `null` for that session, and the overall WER skips it.
- **Test:** `models/speech/tests/test_speech_eval_week2.py::test_harness_does_not_crash_on_empty_references`.
- The contract files were not changed.

## Proposed schema changes (NOT APPLIED — for TL decision)

Shown as JSON fragments. Each needs a CHANGELOG entry with "who asked: Student 2", the reason above, and the TL's decision.

```jsonc
// grade_record — G1, G3, criterion pattern
"criteria": { "items": { "properties": {
  "criterion_id": { "type": "string", "pattern": "^C[0-9]{1,2}$" },
  "confidence":   { "type": "number", "minimum": 0, "maximum": 1 },
  "evidence_quotes": { "type": "array", "minItems": 1 }            // or: allow [] only with flag no_answer
}}},
// grade_record — scope item needs an item
"allOf": [{ "if": { "properties": { "scope": { "const": "item" } } },
            "then": { "required": ["item_id"], "properties": { "item_id": { "type": "string" } } } }],
// grade_record — G6
"human_review": { "properties": {
  "decision": { "enum": ["accepted", "changed", "rejected"] },
  "final_criteria": { "type": "array", "items": { "type": "object",
      "required": ["criterion_id", "score"], "properties": {
        "criterion_id": { "type": "string" }, "score": { "type": "number", "minimum": 0 } } } }
}}
```

```jsonc
// eval_harness_input — E3, E4
"transcripts": { "items": { "properties": {
  "second_text": { "type": "string" }, "second_transcriber": { "type": "string" } } } },
"expert_grades": { "items": { "properties": {
  "item_id":  { "type": "string", "pattern": "^[A-Z]{2,6}[0-9]{0,4}-LO[0-9]{2}-B[1-6]-[0-9]{4}$" },
  "rubric_id": { "type": "string" },
  "criteria": { "type": "array", "items": { "type": "object", "required": ["criterion_id", "score"] } } } } }
```

Cross-field checks that JSON Schema cannot express (score ≤ max_score, total = sum or weighted sum, grade/session match,
transcript turn exists) should go in `contracts/validate.py` as extra checks. Proposal for the TL: Student 2 writes
them after the Monday decisions.

## Dependencies

| Depends on | For | Owner |
|---|---|---|
| Workshop decision on the scale (0–4) and criteria (C1–C4) | G1, max_score const | Experts / TL (requirements-v1 R5, R6) |
| Decision on weighted vs unweighted totals | G2 | Experts / TL |
| Contract numbering (guide vs repo) | CHANGELOG entries | TL |
| Session record (#5) turn structure | E2 | Student 4 |
| Calibration design (Weeks 8–13) | E4 | Student 1, experts |

## Status

| ID | Proposal | Tech lead decision | Date |
|---|---|---|---|
| G1 | evidence quotes required (or with `no_answer`) | PENDING | |
| G2 | weighted vs unweighted total | PENDING | |
| G3 | per-criterion confidence | PENDING | |
| G4 | `low_agreement` vs `council_disagreement` | PENDING | |
| G5 | prompt version per council member | PENDING | |
| G6 | examiner decision in `human_review` | PENDING | |
| E1–E4 | export checks and fields | PENDING | |
| S1 | speech test set outside contract #6 | PENDING | |
| H1 | harness empty-reference fix (code only, no schema change) | DONE on the feature branch; needs PR review | |
