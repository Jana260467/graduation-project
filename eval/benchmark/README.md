# Interviewer model benchmark (Week 2 · Student 1)

Compares 3 candidate interviewer models on the guide's 5 measures with the same 30 AI201 prompts.
Report: [docs/benchmark-week2.md](../../docs/benchmark-week2.md).

| File | What it does |
|---|---|
| [prompts-30.jsonl](prompts-30.jsonl) | 30 Arabic interviewer turns from the AI201 lecture notes: all 7 outcomes, 15 MSA + 15 Egyptian, 13 must return a turn decision. Each has `source.document`, `source.location`, `source.quote` (checked verbatim against the lecture file) |
| [system-prompts-v0.json](system-prompts-v0.json) | The two system prompts (free text / turn decision), same for every model. Actions and languages are filled from contract #1 |
| [prompts.py](prompts.py) | Loads, checks and renders the prompts |
| [run.py](run.py) | Streams the 30 prompts to one model; TTFT, tokens/s, memory, % valid turn decisions → `eval/results/benchmark-<model>-<time>.json` |
| [turn_check.py](turn_check.py) | Strict / lenient turn-decision check against `contracts/turn_decision.v0.schema.json` |
| [memory.py](memory.py) | Memory sampler (nvidia-smi, else /proc/meminfo for the Spark's unified memory) |
| [blind.py](blind.py) | Shuffled Model A/B/C sheet for the experts + private key (`private/`, git-ignored) |
| [score.py](score.py) | Joins the returned scores to the models; flags "no model ≥ 3" |
| [report.py](report.py) | Writes the 5 × 3 table into the report from the results files, each number linked |
| [models-week2.json](models-week2.json) | Model list and swap schedule for Student 3 |

## Rehearse on a laptop (no GPU)
```bash
python platform/serving/mock_vllm.py --port 8000                       # terminal 1
python eval/benchmark/run.py --base-url http://127.0.0.1:8000/v1 \
    --model mock/arabic-examiner --host-label laptop --out eval/results/local-bench-mock.json   # terminal 2
```
The mock always answers with one fixed sentence, so its turn-decision score is 0% — that is expected and shows
the check works. Tests: `python -m pytest eval/tests/test_benchmark.py`.

## On Spark 1
See section 6 of the report. Run `run.py` **on Spark 1 itself** (`--host-label spark-1`) so memory is the Spark's.
