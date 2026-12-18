# Contracts review — Student 1's notes for Monday 11 Jan

Student 1 answers for the **turn-decision** and **question-item** contracts. These are proposals to read
field by field with the TL and Student 3. **No schema file in `contracts/` was changed**: edits happen only
after the TL approves and Student 4 logs them in `docs/contracts/CHANGELOG.md` (plan, section 3).
Ready-to-approve schema files with valid examples: [proposals/](proposals/README.md).
Numbering: the guide calls them #2 (turn decision) and #4 (question item); our repository calls them #1 and #4.

## Turn decision (guide #2, repo #1 `turn_decision.v0.schema.json`)

| Guide asks for | Repo v0 has | Proposal | Who is affected |
|---|---|---|---|
| Actions `ask` / `follow_up` / `close` | 8 actions: greet, ask_question, follow_up, clarify, repeat, encourage, move_on, end_session | `action` ∈ {ask, follow_up, close}, plus optional `follow_up_kind` ∈ {probe, clarify, repeat, encourage} so the voice agent keeps the detail. Mapping: greet → ask (greeting in the first utterance); ask_question, move_on → ask; follow_up, clarify, repeat, encourage → follow_up + kind; end_session → close | Team 2 voice agent (Student 3/4); the benchmark prompt list follows automatically |
| A validator | none | `validator: {name, version, passed, errors[]}` — the check that ran on the model output before it was spoken. In the benchmark this is `eval/benchmark/turn_check.py` | Student 4 (session record stores it) |
| `policy_version` | `model.prompt_version` | Rename to `model.policy_version` (the interviewer policy = prompt + rules); the benchmark already records `policy_version` | Session record |
| Version | `version: 0.1.0` | `0.2.0` once approved; frozen as v1 in Week 3 | — |

Benchmark impact: `run.py` validates against whatever contract is in `contracts/` on the day. Run-1 is on Monday
after the review, so all three models must be run against the **same** contract version; if it changes after
run-1, re-run run-1.

## Question item (guide #4, repo #4 `question_item.v0.schema.json`)

Item schema v0 ([models/qgen/item_schema.v0.json](../../models/qgen/item_schema.v0.json)) is the proposal. It
converts to the current contract without loss of the existing fields (`models/qgen/item_schema.py:to_contract4`).

| Guide field | Repo v0 | Proposal |
|---|---|---|
| ID | `AI201-LO03-B4-0009` | Keep ours (it encodes course, outcome and level; 21 items and the turn-decision contract use it). Guide example is `BLM-3-017`. **TL decides** (plan Q4) |
| Course and blueprint cell / topic | `course_id`, `outcome` | Add `blueprint_cell {cell_id, outcome_id, outcome_text, bloom_level, bloom_name, topic}` |
| Level | Bloom 1–6 | Keep Bloom 1–6 (syllabus and paper use it). If the guide's "level 1–4" is required, add a mapping table agreed with the experts — **TL decides** |
| Question | `question {ar, en}` | Same |
| Expected points | `expected_answer_points` | Same content, `required` becomes mandatory |
| Follow-ups | — | Add `follow_ups[]` (1–3, each with purpose and targeted points) |
| Rubric criteria | — | Add `rubric_criteria[]` (C1–C4 of `rubric.json` + what to look for) |
| Source page | `source_passage {document, location, text}` | `source {document (repo path), location (heading), page (for the experts' PDFs), quote}`; quote must be verbatim (enforced by code) |
| Status (only experts approve) | draft / expert_reviewed / approved / retired, no rule | Same values; **`expert_reviewed` and `approved` require a `review` block with `reviewed_by_role: sme`** |
| Author: model or SME | free string | `author {kind: model or sme, id, prompt_version}` |
| Version | `item_version` | Same |

Data fix done in Week 2 (no schema change): 14 bank items now quote their lecture section word for word.
