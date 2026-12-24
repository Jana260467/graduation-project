# Interviewer model benchmark — Week 2 (Student 1, Team 1)

**Status: method, prompts and tools ready and tested; no model has been measured yet.** The measurements have to
come from Spark 1 (Mon 11 – Tue 12 Jan 2027) and the Arabic scores from the experts (Tue evening or Wed morning).
Until then every cell below says *not measured*. Nothing in this table may be typed by hand: it is filled by
`eval/benchmark/report.py` from the results files, and each number links to its file.

## 1. What is compared

Three candidate interviewer models (from [candidate-interviewer-models.md](candidate-interviewer-models.md), Week 1
proposal). Student 3 serves them on Spark 1 one at a time; the schedule is in
[eval/benchmark/models-week2.json](../eval/benchmark/models-week2.json).

| Slot | When (guide) | Model (Hugging Face ID) | Why it is in the benchmark |
|---|---|---|---|
| run-1 | Mon 11 Jan | `Qwen/Qwen3-32B` | Strong general model, Apache-2.0; Week 1 default for serving numbers |
| run-2 | Tue 12 Jan | `google/gemma-3-27b-it` | Different family (possible second grader later); Gemma licence must be accepted on Hugging Face first |
| run-3 | Tue 12 Jan | `inceptionai/jais-family-30b-16k-chat` | Arabic-native baseline; check it runs on our vLLM version; if not, use the next candidate and log why |

If no model reaches an Arabic mean of 3, a fourth candidate is added and the sponsor is told on Wednesday (guide).

## 2. The five measures (guide, slide 9)

| Measure | How it is measured | Tool |
|---|---|---|
| Arabic quality 1–5 | Experts score every answer **blind** (Model A/B/C, rows shuffled, model names redacted). Mean per model, also split MSA / Egyptian | `blind.py` → experts → `score.py` |
| % valid turn decisions | 13 of the 30 prompts ask for a turn decision. Share of answers that are one JSON object which validates against contract #1 (`contracts/turn_decision.v0.schema.json`) once the runtime envelope is added. **No guided decoding** (the runner refuses `structured_outputs`, `response_format`, `guided_*`). Lenient % (JSON inside a code fence) is reported next to it | `run.py`, `turn_check.py` |
| Time to first token | Streamed; time from sending the request to the first *content* token (what the student waits for). Median and p90 over the 30 prompts. Time to the first reasoning token is kept per prompt too | `run.py` |
| Tokens per second | (output tokens − 1) / time from the first token to the last; mean over the 30 prompts | `run.py` |
| Memory on the Spark | Sampled every 0.5 s during the run on Spark 1: `nvidia-smi` if it reports a number, otherwise `/proc/meminfo` (the Spark's unified memory). The method is printed next to the value | `memory.py` |

## 3. Making it fair (plan, section 4)

1. Same 30 prompts for every model ([prompts-30.jsonl](../eval/benchmark/prompts-30.jsonl)): AI201, all 7 learning
   outcomes, 15 MSA + 15 Egyptian, every prompt quotes its lecture passage (a test checks each quote exists verbatim).
2. Same settings for every model: temperature 0.2, max_tokens 400, top_p 1.0, seed 2027, same system prompts
   ([system-prompts-v0.json](../eval/benchmark/system-prompts-v0.json), policy `interviewer-policy-0.1-bench`). The
   settings and the vLLM version are written into every results file; the report warns if they differ.
3. Blind scoring; the key stays with Student 1 (`eval/benchmark/private/`, git-ignored) until the sheet is returned.
4. No guided decoding when measuring compliance.
5. Measured, not claimed: the table below is generated from results files produced on Spark 1; files from any other
   host are marked as rehearsal.
6. The experts score, never the students. If expert time is missing, the Arabic row stays empty and the TL escalates.

Per-model settings that are *not* sampling settings are allowed only when the model needs them to answer at all, and
are recorded: for Qwen3, `--extra-body '{"chat_template_kwargs": {"enable_thinking": false}}'` (otherwise it spends
its tokens on hidden reasoning before speaking). See [research notes](research/student1-week2-research.md).

## 4. Results

<!-- BENCHMARK-TABLE:START -->
| Measure | `Qwen/Qwen3-32B` | `google/gemma-3-27b-it` | `inceptionai/jais-family-30b-16k-chat` |
|---|---|---|---|
| Arabic quality, experts, blind (1-5) | not measured | not measured | not measured |
| Valid turn decisions, no guided decoding (%) | not measured | not measured | not measured |
| Time to first token, median (ms) | not measured | not measured | not measured |
| Tokens per second, mean | not measured | not measured | not measured |
| Memory on the Spark, peak used (MiB) | not measured | not measured | not measured |

No results files yet: the models are measured on Spark 1 on 11–12 January 2027.
<!-- BENCHMARK-TABLE:END -->

## 5. Recommendation

*Written on Thursday 14 Jan from the table above.* Decision rule proposed to the TL: a model is eligible if its
Arabic mean is ≥ 3 and its strict turn-decision validity is ≥ 90%; among eligible models pick the highest Arabic
mean, and break ties by median TTFT (the student's waiting time). The TL decides (RACI: TL accountable).

**Recommended model:** ____ · **Decided by TL on:** ____

## 6. How to reproduce (on Spark 1)

```bash
# once per model, after Student 3 says it answers /v1/models
python eval/benchmark/run.py --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-32B \
    --host-label spark-1 --run-label run-1 \
    --extra-body '{"chat_template_kwargs": {"enable_thinking": false}}'
python eval/benchmark/run.py --base-url http://127.0.0.1:8000/v1 --model google/gemma-3-27b-it --host-label spark-1 --run-label run-2
python eval/benchmark/run.py --base-url http://127.0.0.1:8000/v1 --model inceptionai/jais-family-30b-16k-chat --host-label spark-1 --run-label run-3

# blind sheet for the experts (key stays private)
python eval/benchmark/blind.py eval/results/benchmark-qwen-qwen3-32b-*.json eval/results/benchmark-google-gemma-3-27b-it-*.json \
    eval/results/benchmark-inceptionai-jais-family-30b-16k-chat-*.json
# after the experts return it
python eval/benchmark/score.py --sheet returned.csv --key eval/benchmark/private/blind-key-week2.json
python eval/benchmark/report.py <the three results files> --scores eval/results/benchmark-arabic-scores.json
```
