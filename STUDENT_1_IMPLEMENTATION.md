# Student 1 implementation — Week 2 (Team 1 lead: interviewer, questions, evaluation)

This explains what Student 1 had to do in Week 2, what was built, how it works and what is still open, so
that Student 1 can present and defend it. Tests and evidence: [TESTING_REPORT.md](TESTING_REPORT.md).
Course and objectives: [COURSE_DOCUMENTATION.md](COURSE_DOCUMENTATION.md).

## 1. What Student 1 is responsible for (Week 2 plan, section 6)

Role: **ML** in the guide, lead of Team 1. Owns exit item **4** (benchmark report) and exit item **6** (item
schema and generation prompt); answers for the **turn-decision** and **question-item** contracts on Monday.

| Deliverable (plan 7A) | Must contain | Where it is now |
|---|---|---|
| Benchmark prompts | 30 Arabic interviewer turns from AI201, all 7 outcomes, MSA + Egyptian, source of each, ≥10 returning a turn decision; a test checks count and fields | [eval/benchmark/prompts-30.jsonl](eval/benchmark/prompts-30.jsonl) |
| Benchmark runner + tests | Streamed TTFT, tokens/s, memory, % valid turn decisions, blind sheet; passes CI against the mock server | [eval/benchmark/](eval/benchmark/README.md) |
| Benchmark results | 30 answers per model with timings, memory, versions; expert scores | **Needs Spark 1 and the experts** (Jan 11–13). Tools ready |
| Benchmark report | 5 measures × 3 models, method, versions, recommendation | [docs/benchmark-week2.md](docs/benchmark-week2.md) — method written, table generated empty |
| Item schema v0 | JSON Schema + 2 examples with the guide's fields | [models/qgen/item_schema.v0.json](models/qgen/item_schema.v0.json), [examples/](models/qgen/examples/) |
| Generation prompt v0 | Input one cell + sources, output items only, sources cited, trial output, none approved | [models/qgen/generation-prompt-v0.md](models/qgen/generation-prompt-v0.md), [trial/](models/qgen/trial/) |
| Team 1 status note | Status of Team 1's exit items, blockers | [docs/status-notes/team1-week2.md](docs/status-notes/team1-week2.md) |
| Research (3 questions) | Compliance without guided decoding; Bloom paper → prompt; chat templates | [docs/research/student1-week2-research.md](docs/research/student1-week2-research.md) |
| Contract review prep | Turn decision, question item | [docs/contracts/student1-review-notes-week2.md](docs/contracts/student1-review-notes-week2.md); ready-to-approve v0.2 schemas + examples in [docs/contracts/proposals/](docs/contracts/proposals/README.md) |
| Expert work prepared | Scoring guide, item review sheet and tool | [docs/expert-guide-week2.md](docs/expert-guide-week2.md), [models/qgen/review_sheet.py](models/qgen/review_sheet.py) |
| Model list + swap schedule for Student 3 | | [eval/benchmark/models-week2.json](eval/benchmark/models-week2.json) |
| Course materials (requested by the project owner) | Original course, LOs, mapping, sources | [course_materials/](course_materials/README.md), [COURSE_DOCUMENTATION.md](COURSE_DOCUMENTATION.md) |

Not Student 1's and **not touched**: speech recordings and requirements v1 (Student 2, open PR #29), base
services and vLLM service (Student 3), Keycloak, monitoring, CHANGELOG, `docs/course/` handover (Student 4).
No schema file in `contracts/` was changed: contract changes need the TL's approval first.

## 2. How the system works, input to output

```
course/AI201/ (syllabus, 7 lecture units, 21 items, rubric)
   │  parsed by models/qgen/course.py  (outcomes, units, sections, blueprint cells)
   ├──► eval/benchmark/prompts-30.jsonl ──► run.py ──(stream, no guided decoding)──► vLLM on Spark 1
   │        30 turns, each quoting a section            │ TTFT, tok/s, memory, turn_check vs contract #1
   │                                                     ▼
   │                                  eval/results/benchmark-<model>.json  (one per candidate)
   │                                                     │ blind.py → sheet A/B/C (key private) → experts 1–5
   │                                                     │ score.py → arabic scores
   │                                                     ▼ report.py
   │                                  docs/benchmark-week2.md  (5 measures × 3 models, every number linked)
   │
   ├──► models/qgen/generate.py  (one blueprint cell + its lecture unit → prompt v0 → model)
   │        → checks: JSON, schema v0, quote verbatim in cited section, right document, contract #4
   │        → models/qgen/trial/<cell>/*.json  (status draft; only an SME review can approve)
   │
   └──► course_materials/build_lo_mapping.py → outline, LOs, LO → material → question mapping
```

## 3. Each feature and how it works

### 3.1 The 30 benchmark prompts
One JSON line per interviewer turn: `prompt_id`, `outcome_id`, `unit`, `variety` (msa / ar-EG), `turn_type`
(ask, follow_up, repeat, encourage, close, student_question), `expects_turn_decision`, `item_id` (a real bank
item), `bloom_level`, `source {document, location, quote}`, `student_turn`, `instruction`, and for the 13
turn-decision prompts `acceptable_actions` and `session_state`. Coverage: LO01 4, LO02 5, LO03 5, LO04–LO07 4
each; 15 MSA, 15 Egyptian. They test what the examiner must do well: ask one question, follow up without giving
the answer, repeat or clarify on request, calm an anxious student, refuse to teach during the exam, close
without a grade. `prompts.py` renders each one the same way for every model: the quoted passage, the bank
question, the session state, what the student said, and the task.

### 3.2 The runner (`run.py`)
1. Checks the prompt file (every quote must be in the lecture section) and the server (`/v1/models`, `/version`).
2. Refuses any request field that turns on guided decoding.
3. One warm-up request, then the 30 prompts, streamed, with the same settings (temperature 0.2, max_tokens 400,
   top_p 1, seed 2027), while `memory.py` samples memory every 0.5 s.
4. Per prompt it stores the answer, TTFT (first spoken token), time to first token of any kind, tokens/s,
   finish reason, and for turn-decision prompts the strict/lenient validity and the action.
5. Writes a results file in the project's harness format (`component: interviewer_benchmark`) with all
   settings and versions. A failed request is recorded and the run continues.

**Turn-decision check (`turn_check.py`).** The model writes only the decision fields; the runtime envelope
(session, turn, time, model) is added; the whole object is validated with the contract's own validator.
*Strict* = the answer is exactly one JSON object (headline); *lenient* = JSON found inside a fence.

### 3.3 Blind sheet, scoring, report
`blind.py` merges the results files, gives each model a random letter, shuffles all 90 rows, removes model
names from answers, refuses to write the sheet if a name survives, and writes the key to a git-ignored folder.
`score.py` checks every score is 1–5, joins letters back to models and flags "no model ≥ 3" (guide: add a
fourth candidate). `report.py` writes the table into the report from the files, linking each number, marking
anything not produced on Spark 1 and warning if settings differ.

### 3.4 Item schema v0
The guide's fields as a JSON Schema: ID, course, blueprint cell (outcome × Bloom + topic), question, expected
points, follow-ups, rubric criteria (C1–C4), source (document, section, page, verbatim quote), status, review,
author (model or SME + prompt version), version. Rules: `expert_reviewed`/`approved` need an SME review;
`item_schema.py` adds what JSON Schema cannot check (weights sum to 1, follow-ups target real points, quote is
in the cited section, the cell exists) and converts every item to a valid contract #4 item, so it is compatible
with everything built in Week 1.

### 3.5 Generation prompt v0 and the trial
The prompt gets one cell and that outcome's lecture unit, a definition of the Bloom level, and one example item
from another outcome (the Bloom paper's findings). The model writes only question, points, follow-ups, rubric
criteria and source; the code sets ID, cell, status `draft`, author and version, and rejects any item with a
quote that is not in the cited section, a citation of another lecture, or a self-set approval. Trial: cells
AI201-LO03-B4 (Egyptian) and AI201-LO05-B5 (MSA), 3 items each, all accepted, none approved. **The trial answers
were produced with Claude Opus 5.5 in the development session because no Spark is available before January**;
this is recorded in each item's `author.id`. The same commands re-run on Spark 1 with the chosen model.

### 3.6 Course materials
`build_lo_mapping.py` parses the course package and writes the inventory (with SHA-256), the outline, the
learning objectives (`.md` + `.json`) and the mapping (`.md` + `.json`). It found two real problems in the
Week 1 package: 14 bank items whose source passage was not word for word (fixed) and 4 items above their
outcome's Bloom level (left for the experts).

## 4. Files created or modified

**Created:** `eval/benchmark/` (prompts-30.jsonl, system-prompts-v0.json, prompts.py, run.py, turn_check.py,
memory.py, blind.py, score.py, report.py, models-week2.json, README.md, private/.gitignore) ·
`eval/tests/test_benchmark.py` · `models/qgen/` (item_schema.v0.json, item_schema.py, course.py,
generation_prompt_v0.json, generation-prompt-v0.md, generate.py, README.md, examples/ ×2, trial/ ×2 cells,
tests/test_qgen.py) · `course_materials/` (build script, README, 01–05) · `tests/test_course_materials.py` ·
`docs/benchmark-week2.md` · `docs/research/student1-week2-research.md` ·
`docs/contracts/student1-review-notes-week2.md` · `docs/contracts/proposals/` (v0.2 schemas, examples) · `tests/test_contract_proposals.py` · `docs/status-notes/team1-week2.md` ·
`COURSE_DOCUMENTATION.md` · `STUDENT_1_IMPLEMENTATION.md` · `TESTING_REPORT.md`.

**Modified (small, backward compatible):**
| File | Change |
|---|---|
| `platform/serving/openai_stream.py` (Student 3's client, reused) | Optional `extra_body`; keeps reasoning tokens apart; adds `ttft_any_s`, `finish_reason`, `served_model`. Existing callers unchanged; their tests pass |
| `eval/harness/results.v0.schema.json` | Two new `component` values: `interviewer_benchmark`, `question_generation` |
| `course/AI201/question_bank/` (14 items) | `source_passage` now verbatim; `item_version` 0.1.0 → 0.1.1 |
| `pyproject.toml` | Test path and import path for `models/qgen` |
| `.github/workflows/ci.yml`, `scripts/check_all.sh` | Course-materials check and item-schema validation |
| `.vscode/launch.json`, `.vscode/tasks.json` | Run configurations for the benchmark, the prompt and the mapping |
| `README.md` | Week 2 section, commands, layout rows |

## 5. How to run it (another person, from the README)

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest                                         # all tests pass
bash scripts/check_all.sh                                # everything CI runs
```
On Spark 1: section 6 of [docs/benchmark-week2.md](docs/benchmark-week2.md).

## 6. Integration with the existing project and the other students

* Reuses the contract validator (`contracts/validate.py`), the harness results format, the streaming client and
  the mock vLLM server; validates against the existing turn-decision contract; every new item converts to the
  existing question-item contract.
* Student 2's open PR #29 was merged with this branch in a scratch copy: **no conflicts, 144 tests passed**,
  contracts 6/6, course materials up to date.
* Depends on others: Student 3 serves the models (schedule in `models-week2.json`) and should add
  `--reasoning-parser qwen3`; the experts score the sheet and hand over their course files; the TL decides the
  contract changes, the item ID format and the model.

## 7. What to expect in the discussion

* **"Where did the course come from?"** It was chosen by scoring three candidates and written for the project in
  Week 1 following AIMA 4th ed.; it is not yet expert-verified; the experts' originals are due Tuesday of Week 2.
* **"How do you know a question belongs to an objective?"** The ID and the blueprint cell say the objective and
  level, and the code checks the quoted passage is word for word in a section of that objective's lecture unit.
* **"Why no guided decoding?"** With it every model scores 100% and the measure is useless; we want to know which
  model follows the format by itself, because that is what the voice agent depends on.
* **"Why is the sheet blind?"** So the experts' Arabic scores are not biased by a model's reputation.
* **"Why strict and lenient?"** Strict is what the voice agent can use as-is; lenient shows whether a model only
  adds a code fence (fixable) or cannot produce the format.
* **"Why TTFT to the first content token?"** That is how long the student waits for the examiner to speak.
* **"Who wrote the trial items?"** Claude Opus 5.5 in the development session, labelled as such; none approved;
  re-run on Spark 1 on Wednesday.
* **"Is anything measured yet?"** No real model has been measured. The tools are tested against mock servers;
  the numbers come from Spark 1 in January. The report cannot show a number that is not in a results file.
