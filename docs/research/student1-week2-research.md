# Student 1 research notes — Week 2

The plan asks Student 1 to research three questions. Sources were checked on 18 Dec 2026; anything marked
**verify Sunday** must be confirmed on Spark 1 with our actual vLLM version.

## 1. How to measure turn-decision compliance without guided decoding

**Problem.** vLLM can force output to match a JSON schema (structured outputs). If we used it, every model would
score 100% and the measure would say nothing (plan, fairness rule 4).

**What switches it on (vLLM docs, *Structured outputs*).** It is available by default but only applies when the
request asks for it: `structured_outputs` (choice / regex / json / grammar / structural_tag) or `response_format`
(`json_object`, `json_schema`). The old `guided_json`, `guided_regex`, `guided_choice`, `guided_grammar`,
`guided_whitespace_pattern`, `guided_decoding_backend` fields were removed in v0.12.0.

**What we do (`eval/benchmark/run.py`, `turn_check.py`).**
* The runner refuses every one of those fields in `--extra-body` (current and removed names), and records
  `guided_decoding: false` in the results file.
* The format is given only in the system prompt. The list of allowed actions and languages is read from
  `contracts/turn_decision.v0.schema.json`, so the prompt follows the contract if the TL changes it.
* The model writes only the decision fields (action, item_id, bloom_level, utterance, language, reason). The
  runtime always knows the envelope (contract, version, session_id, turn_index, decided_at, model, time left), so
  we add it and validate the **whole** object with the same validator as `contracts/validate.py`.
* **Strict** (headline %): the whole answer is one JSON object that validates. **Lenient**: JSON inside a code
  fence or the first `{...}` that validates. The gap tells "cannot follow the format" from "adds a fence".
  A leaked `<think>…</think>` block is removed first.
* We also report whether the chosen action is one of the acceptable actions for that prompt
  (`acceptable_actions` in the prompt file) — a sanity check, not one of the guide's 5 measures.

## 2. What the Bloom question-generation paper means for the prompt

Scaria et al., AIED 2024 (arXiv:2408.04394; our [note](../paper-notes/bloom-question-generation.md)): 78% of
generated questions were high quality but only ~66% matched the intended Bloom level; the best prompt
(chain-of-thought + level definitions + expert examples) gave 73% level match; an LLM judge over-labelled
Apply/Analyze; Create was hardest; no course material was given to the models.

What we did in [generation prompt v0](../../models/qgen/generation-prompt-v0.md):
1. Each request is **one** cell, with a definition of that level and typical Arabic verbs.
2. One example item at the nearest level from another outcome.
3. "Think about the level before writing, but do not write your reasoning" — the output must be items only.
4. The whole lecture unit is given as source pages and every item must quote it word for word (the paper's
   missing piece); code verifies the quote.
5. No item can be approved by the model or by us: `draft` until an expert reviews it, and the experts check the
   level, because neither the generator nor an LLM judge can be trusted on it.

## 3. The candidate models' chat templates on our vLLM version

| Model | What we know | What the runner does | Verify Sunday |
|---|---|---|---|
| Qwen3-32B | Hybrid thinking: reasoning is on by default; switched off per request with `chat_template_kwargs: {"enable_thinking": false}` (vLLM docs, *Reasoning outputs*). With `--reasoning-parser qwen3` the thinking text arrives in `delta.reasoning` (formerly `reasoning_content`) | `models-week2.json` sets `enable_thinking: false`. `openai_stream.py` keeps reasoning apart from the spoken text and records both TTFT to first content and to first token of any kind | `start_vllm.sh` (Student 3) does not set `--reasoning-parser` today. Ask Student 3 to add `--reasoning-parser qwen3` for run-1; without it and with thinking on, `<think>` may appear in content: `turn_check` strips it, but TTFT then includes the thinking |
| Gemma 3 27B it | The Gemma family has no separate system role; earlier Gemma templates raised "System role not supported", and Gemma 3's template is reported to merge the system text into the first user turn. The template enforces user/assistant alternation | Same two messages (system + user) for every model | Render the template once: `tokenizer.apply_chat_template([...system, user...])` and check the system text is kept. If the template rejects it, pass `--chat-template` with a version that merges it, and log that in the results file |
| Jais 30B chat | Custom architecture (`trust_remote_code`); its card gives its own prompt format | Same messages | Does vLLM load it on our version? Does the tokenizer have a chat template, or is `--chat-template` needed? If it will not serve, use the fallback (`models-week2.json`) and log why |

Newer families have appeared since Week 1 (for example Gemma 4 and newer Qwen releases appear in the vLLM
forums). The candidate list is the TL's decision; if one of the three fails, the fallback list is used first.

## Sources
* vLLM, *Structured outputs*: https://docs.vllm.ai/en/stable/features/structured_outputs/
* vLLM, *Reasoning outputs*: https://docs.vllm.ai/en/stable/features/reasoning_outputs/
* vLLM forum, *Problem with Gemma3 and vLLM*: https://discuss.vllm.ai/t/problem-with-gemma3-and-vllm/2084
* Hugging Face, Gemma "System role not supported": https://huggingface.co/google/gemma-2-27b-it/discussions/9
* Scaria et al., AIED 2024, arXiv:2408.04394
