# Testing report — Student 1, Week 2

**Run on:** 18 Dec 2026, Linux container, Python 3.13.18 and Python 3.11 (the CI version), branch
`claude/project-thread-d3xgqd`. No GPU and no Spark: everything that needs Spark 1 or the experts is listed under
*Not tested* below.

## 1. Summary

| | Result |
|---|---|
| Whole test suite (`python -m pytest`) | **94 passed**, 0 failed (before this work: 39 passed) — same on Python 3.11 |
| New tests | 55: `eval/tests/test_benchmark.py` 16 · `models/qgen/tests/test_qgen.py` 12 · `tests/test_course_materials.py` 24 · `tests/test_contract_proposals.py` 3 |
| `bash scripts/check_all.sh` (same steps as CI) | exit 0: contracts 6/6 valid · course materials up to date · item schema 8/8 valid · 94 tests · eval harness on the sample export |
| Dependencies | `pip install -r requirements.txt` — no new packages were needed (jsonschema, requests, pytest already there) |
| Existing features | All 39 existing tests still pass; `llm_smoke.py`, `bench.py`, the eval harness and `contracts/validate.py` were run by hand and work as before |

## 2. What each new test proves

### Benchmark (`eval/tests/test_benchmark.py`, against a mock vLLM with three fake models)
| Test | Proves |
|---|---|
| `test_thirty_prompts_with_valid_fields_and_sources` | 30 prompts, unique IDs, every field valid, every quote found **word for word** in its lecture section, every item ID exists in the bank with the same LO and Bloom level |
| `test_prompts_cover_all_outcomes_both_varieties_and_turn_decisions` | All 7 LOs, ≥10 MSA and ≥10 Egyptian, ≥10 turn-decision prompts (the guide's minimums) |
| `test_same_system_prompt_for_every_prompt_and_contract_actions_listed` | Only two system prompts exist (fairness), and the turn-decision prompt lists exactly the contract's actions |
| `test_check_prompt_catches_invented_quote` | A quote that is not in the course is rejected |
| `test_turn_check_strict_lenient_invalid`, `test_turn_check_ignores_leaked_think_block` | Strict/lenient compliance, wrong action, invented field, `<think>` block |
| `test_guided_decoding_is_refused` | `response_format`, `structured_outputs`, `guided_json` are refused |
| `test_runner_measures_all_machine_columns` | 30 answers, TTFT, tokens/s, 100% valid for a model that answers correctly, vLLM version and settings recorded, results file valid |
| `test_runner_strict_vs_lenient_and_invalid` | Fenced JSON → 0% strict / 100% lenient; prose → 0% |
| `test_runner_refuses_model_not_served`, `test_runner_refuses_server_down` | Clear error instead of a broken results file |
| `test_blind_sheet_has_no_model_names` | 90 shuffled rows, labels A/B/C only, no model name anywhere (a "Qwen" inside an answer is redacted), scores empty |
| `test_blind_key_folder_is_git_ignored` | The key cannot be committed by accident |
| `test_score_unblinds_and_flags_weak_arabic` | Means per model; "no model ≥ 3" flag; scores outside 1–5 and missing scores are refused |
| `test_report_fills_table_with_links_and_marks_non_spark` | Table filled from files with links, empty Arabic row says *not measured*, non-Spark results marked |

### Item schema and generation (`models/qgen/tests/test_qgen.py`)
| Test | Proves |
|---|---|
| `test_schema_has_every_field_the_guide_asks_for` | ID, course, blueprint cell + topic, question, expected points, follow-ups, rubric criteria, source, status, author, version are required |
| `test_two_examples_validate_and_convert_to_contract_4` | Both examples pass the schema and the content rules, and convert to a valid contract #4 item |
| `test_trial_output_two_cells_valid_cited_and_none_approved` | 2 cells, 6 items, all valid, all `draft`, all cite a verbatim source, report says 0 approved |
| `test_only_an_sme_review_allows_approved` | `approved` without an SME review is invalid; a "student" reviewer is invalid |
| `test_content_checks_catch_bad_items` | Invented quote, weights ≠ 1, follow-up to a missing point are caught |
| `test_blueprint_cells_come_from_the_syllabus` | 27 cells = sum of highest Bloom levels; a cell above the syllabus level is refused |
| `test_prompt_contains_cell_sources_and_rules` | The prompt has the cell, the lecture headings and the approval rule; n > 5 refused |
| `test_pipeline_rejects_bad_model_output` | A model that sets `status: approved` or cites the wrong lecture is rejected; prose is rejected |
| `test_expert_review_sheet_round_trip` | Review sheet made; a "student" reviewer and approval without `bloom_ok = yes` are refused; an expert's approval is written with an SME review block and the item still validates |
| `test_pipeline_against_mock_server` | The live call path works and a non-JSON answer is rejected without a crash |

### Contract proposals (`tests/test_contract_proposals.py`)
| Test | Proves |
|---|---|
| `test_proposal_examples_validate` | Both v0.2 proposal schemas are valid JSON Schema and their examples validate |
| `test_every_v0_action_maps_to_a_valid_v02_decision` | Each of the 8 v0 actions maps to a valid ask / follow_up / close decision |
| `test_follow_up_needs_a_kind_and_approval_needs_an_sme` | The two new rules are enforced |

### Course materials (`tests/test_course_materials.py`)
| Test | Proves |
|---|---|
| `test_generated_course_material_files_are_up_to_date` | `course_materials/` matches the course files (`--check`) |
| `test_learning_objectives_extracted_from_syllabus` | LO01–LO07 text is exactly the syllabus text and each lecture file exists |
| `test_bank_item_quotes_its_section_verbatim` (×21) | Every question-bank item quotes its cited section word for word |
| `test_mapping_covers_every_objective_with_material_and_questions` | Every LO has sections, bank items and benchmark prompts |

## 3. Manual runs (real commands, real output)

Mock server: `python platform/serving/mock_vllm.py --port 8000`.

```
$ python eval/benchmark/run.py --base-url http://127.0.0.1:8000/v1 --model mock/arabic-examiner --host-label laptop --out eval/results/local-bench-mock.json
...
BM30: TTFT    17.2 ms   236.8 tok/s  turn-decision INVALID
  prompts_total                          30
  prompts_failed                         0
  ttft_median                            17.3 ms
  tokens_per_s_mean                      234.07 tok/s
  turn_decision_valid_pct                0.0 %          <- expected: the mock always answers with one sentence
  memory_peak_used                       407.9 MiB      <- this container's memory via /proc/meminfo
```
These are **mock numbers that only show the tool works**; they say nothing about any model.

```
$ python eval/benchmark/run.py ... --model nope                      -> error: model 'nope' is not served ... (exit 2)
$ python eval/benchmark/run.py ... --extra-body '{"response_format":{"type":"json_object"}}'
                                                                     -> error: extra-body may not switch on guided decoding (exit 2)
$ python eval/benchmark/run.py --base-url http://127.0.0.1:8999/v1 --model m   -> error: cannot list models ... (exit 2)
$ python eval/benchmark/report.py eval/results/local-bench-mock.json --print
| Valid turn decisions, no guided decoding (%) | [0.0](../eval/results/local-bench-mock.json) |
- ⚠️ `mock/arabic-examiner`: produced on `laptop`, not Spark 1 — rehearsal only, does not count for the exit item.
$ python models/qgen/generate.py --cell AI201-LO02-B3 --n 1 --base-url http://127.0.0.1:8000/v1 --model mock/arabic-examiner
response rejected: response is not JSON: Expecting value at char 0
$ python models/qgen/generate.py --cell AI201-LO01-B6 --print-prompt
error: "unknown blueprint cell AI201-LO01-B6; cells exist only up to each outcome's highest Bloom level in syllabus.md" (exit 2)
$ python models/qgen/generate.py --cell AI201-LO03-B4 --n 3 --variety ar-EG --response-file ... --author-model "claude-opus-5-5 (...)"
accepted AI201-LO03-B4-0022 / 0023 / 0024
$ python models/qgen/generate.py --cell AI201-LO05-B5 --n 3 --variety msa --response-file ...
accepted AI201-LO05-B5-0025 / 0026 / 0027
$ python course_materials/build_lo_mapping.py --check     -> course_materials index files are up to date
$ python platform/agent/llm_smoke.py --model mock/arabic-examiner   -> TTFT 18 ms ... OK      (existing feature, unchanged)
$ python platform/serving/bench.py --base-url http://127.0.0.1:8000/v1 --model mock/arabic-examiner --runs 2   (existing, unchanged)
```

## 4. Tested, partly tested, not tested

| Feature | Status | Why / what is left |
|---|---|---|
| 30 prompts: count, fields, coverage, verbatim sources | **Tested** | — |
| Runner: streaming, TTFT, tokens/s, results file, errors | **Tested** against mock servers | Real model latency only on Spark 1 |
| Turn-decision compliance (strict/lenient), no guided decoding | **Tested** | — |
| Memory sampler | **Partly tested**: `/proc/meminfo` path ran here; `nvidia-smi` path not run (no GPU) | Check on Spark 1 which method reports unified memory |
| Reasoning tokens (Qwen3 `delta.reasoning`) | **Partly tested**: client code handles both field names; no thinking model available here | Run-1 on Spark 1 |
| Blind sheet, scoring, report | **Tested** with fake scores in tests only | Real expert scores |
| Item schema v0, examples, contract #4 conversion | **Tested** | TL approval of the contract change |
| Generation pipeline checks | **Tested** (good, bad, non-JSON, wrong citation, self-approval) | — |
| Generation trial content | **Partly tested**: items validated by code; produced with Claude Opus 5.5 in the development session | Re-run with the chosen model on Spark 1; experts review |
| Course materials generation | **Tested** | Experts' original files |
| Benchmark on the 3 candidate models | **Not tested** | Needs Spark 1 (Mon–Tue 11–12 Jan) |
| Expert Arabic scores, model recommendation | **Not tested** | Needs experts and TL |
| Integration with Student 2's open PR #29 | **Tested** by a trial merge (see STUDENT_1_IMPLEMENTATION.md §6) | Final check after both PRs merge |

## 5. Warnings seen

None that affect functionality. pip printed a notice that a newer pip exists.
