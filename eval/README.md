# Evaluation harness (Student 1)

Reads **one session export per file** (contract #6), computes metrics, writes a results file in the harness
results format ([harness/results.v0.schema.json](harness/results.v0.schema.json)), which every measured number in the
project uses (Arabic check, speech smoke test, serving numbers).

```bash
cd eval
python -m harness.run --input sample_exports --output results/eval-run.json
```
On a Spark: same command after `pip install -r requirements.txt` (pure Python, no GPU needed).

| Metric | Meaning | From |
|---|---|---|
| `wer` | Word error rate of student-turn transcripts vs human references (Arabic-normalised) | Student 2 |
| `question_stacking_rate` | Share of examiner turns with more than one question (should be 0) | voice-AI paper |
| `llm_ttft` | Time to first token of examiner turns (mean, median, p95) | contract #5 latency |
| `grade_agreement` | Mean absolute difference between council grade and mean expert grade (0–1 scale) | contract #2 vs references |

Tests: `pytest eval/tests`. Arabic quality check: [arabic_check/README.md](arabic_check/README.md).
