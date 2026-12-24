# Team 1 status note — Week 2 (send before Thu 14 Jan, 14:00)

**From:** Student 1 (Team 1 lead) · Student 2 adds the speech rows
**Prepared:** 18 Dec 2026, before Week 2. Everything that needs Spark 1, the experts or the TL is *ready, not
done*. Update the Status column on Thursday from the evidence.

## Student 1 deliverables (plan, section 7A)

| Deliverable | Status now | Evidence | Still needed |
|---|---|---|---|
| 30 benchmark prompts | **Done** (draft for review) | `eval/benchmark/prompts-30.jsonl`; `eval/tests/test_benchmark.py` checks count, fields, all 7 LOs, 15 MSA / 15 Egyptian, 13 turn-decision prompts, each quote verbatim | Merge by PR (Sunday) |
| Benchmark runner + tests | **Done** | `eval/benchmark/run.py`, `turn_check.py`, `memory.py`; runs against the mock server in CI | — |
| Blind sheet | **Done** | `eval/benchmark/blind.py`; test shows the sheet has no model names | — |
| Benchmark results (3 models) | Not started — needs Spark 1 | — | Student 3 serves run-1 Mon, run-2/3 Tue (`eval/benchmark/models-week2.json`) |
| Expert Arabic scores | Not started — needs experts | `score.py` ready | 2 h of expert time, Tue evening or Wed morning |
| Benchmark report | Method written; table empty | `docs/benchmark-week2.md` (filled by `report.py`) | All 15 cells from Spark 1 + recommendation Thu |
| Item schema v0 + 2 examples | **Done** (draft for TL review) | `models/qgen/item_schema.v0.json`, `models/qgen/examples/` validate and convert to contract #4 | Monday review; contract changes logged by Student 4 |
| Generation prompt v0 + trial | **Done** with a development-session model | `models/qgen/generation-prompt-v0.md`, `trial/` (2 cells, 6 draft items, all cite a verbatim source, none approved) | Re-run on Spark 1 with the chosen model (Wed) |
| Contract review notes | **Done** | `docs/contracts/student1-review-notes-week2.md`, v0.2 schemas in `docs/contracts/proposals/` (examples validate) | TL decisions Monday |
| Course materials and LO mapping | **Done** | `course_materials/`, `COURSE_DOCUMENTATION.md` | Experts' originals (Tue) |

## Week 1 carry-overs owned by Student 1

| Item | Status | Next step |
|---|---|---|
| 2 – Charters agreed, mismatches resolved (with Student 3) | 4 mismatches listed in `docs/charter-gives-needs-check.md` | Proposed: (a) Team 1 gives a contract #6 draft on Monday; (b) contract #2 added to Team 2's needs table; (c) TL books the Arabic expert; (d) Student 4 books IT on Monday. Agree with Student 3, TL signs (by Tue 12 Jan) |
| 4 – Rubric owners and examiners named | Names blank in `docs/examiners-and-rubric-owners.md` | TL and SME give names and booked hours; Student 1 fills the file (by Tue 12 Jan) |
| 9b – Arabic check with an expert | Folded into the Week 2 benchmark | The blind scoring of the benchmark is the Arabic check |

## Student 2 rows (speech, requirements)

Student 2's Week 2 work is in an open pull request (#29, `feature/student2-week2`). Student 2 fills these rows.

| Deliverable | Status | Evidence |
|---|---|---|
| Requirements v1 signed | Draft ready, **not signed** (workshop Sun 10 Jan, signing Thu 14 Jan) | docs/requirements-v1.md (PR #29) |
| 10 speakers recorded with consent | **Not started**: tools ready and tested; waits for DPO approval of protocol v0.2, the `speech-raw` key from Student 4 and 10 volunteers | models/speech/, docs/speech/ (PR #29) |
| Week 1 carry-over 10: three clips, first WER | **Done 21 Dec 2026**: microphone fixed (16 kHz refusal → capture at 48 kHz and resample; quiet input blocked with advice; PyAV decoding fix) and tested on the laptop; 3 read clips, faster-whisper large-v3, **WER 21.4%** | models/speech/audio_input.py, mic_check.py, tests/test_mic_fix.py |

## Blockers and risks

* Spark 1 must serve each model on schedule; if Sunday slips, the benchmark moves into Tue–Wed (plan, section 10).
* Expert time for blind scoring is not booked yet → TL.
* `start_vllm.sh` does not set `--reasoning-parser`; ask Student 3 to add `--reasoning-parser qwen3` for Qwen3.
* The guide's item ID / level format is an open TL decision (plan question 4).
