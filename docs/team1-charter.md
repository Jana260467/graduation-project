# Team 1 charter – Models (interviewer, questions, speech, grading, evaluation)

**Version:** draft for Sunday 3 Jan 2027 · **Lead:** Student 1 · **Members:** Student 1, Student 2 · **Agreed on:** ____

## Mission
Make the AI examiner *say the right thing and grade it fairly* in Arabic: ask grounded, one-at-a-time questions at
the intended Bloom level, understand Egyptian Arabic speech, and produce grades a human examiner agrees with —
and prove it with measured numbers from the evaluation harness.

## What Team 1 owns
| Area | Owner | Repository folder |
|---|---|---|
| Interviewer behaviour, turn decisions (contract #1) | Student 1 | `eval/`, `contracts/` |
| Question items, Bloom levels, pilot course bank (contract #4) | Student 1 | `course/AI201/`, `contracts/` |
| Evaluation harness and metrics | Student 1 (WER metric: Student 2) | `eval/harness/` |
| Speech recognition choice and WER testing | Student 2 | `models/speech/` |
| Grade record and grading council (contract #2) | Student 2 | `contracts/` |
| Eval harness input format (contract #6) | Student 2 | `contracts/` |
| Recording protocol for the speech test set | Student 2 | `docs/recording-protocol.md` |

## What Team 1 gives
| To | What | When |
|---|---|---|
| Students 3, 4 | Contract #1 Turn decision | Mon 4 Jan |
| Student 4 | Item ID format `<COURSE>-LO<nn>-B<bloom>-<nnnn>` | Mon 4 Jan |
| Student 3 | List of models to check on vLLM | Mon 4 Jan |
| Students 3, 4 | Contract #2 Grade record | Tue 5 Jan |
| Student 4 | Speech model name and version (`asr_version`) | Tue 5 Jan |
| Student 2 | Eval harness skeleton (for the WER metric) | Wed 6 Jan |
| Everyone | Arabic quality check results | Tue 5 Jan evening |

## What Team 1 needs
| From | What | When |
|---|---|---|
| Student 3 | vLLM running on Spark 1, model ID, contract #3 | Tue 5 Jan noon |
| Student 3 | Spark 2 access for the speech test | Wed 6 Jan morning |
| Student 4 | Repository link; contract #5 (contract #6 is built from it) | Mon 4 Jan |
| Experts | An Arabic reader to rate model answers | Tue 5 Jan |
| DPO | Approval to record the 3 clips | Tue 5 Jan |

## Working agreements
- Stand-up 9:30 daily (15 min): yesterday, today, blockers.
- Done = runs on a Spark, has a test or a measured number, works through the contracts, Team 2 has seen it work.
- All work by pull request; contracts change only through the tech lead; no audio or personal data in Git.

## Week 1 success measures
Arabic check of 2–3 models with expert ratings · contracts #1, #2, #4, #6 approved · 3 clips transcribed with a
first WER · eval harness skeleton running with a test · recording protocol reviewed.
