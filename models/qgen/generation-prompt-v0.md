# Generation prompt v0 (`qgen-prompt-0.1`)

**Input:** one blueprint cell (one learning outcome × one Bloom level) and its source pages (the lecture unit
of that outcome). **Output:** items in [item schema v0](item_schema.v0.json), nothing else. Every item cites its
source passage. Experts approve before any exam use. The exact text is in
[generation_prompt_v0.json](generation_prompt_v0.json); `generate.py --print-prompt` shows it rendered for a
cell (both trial prompts are saved in [trial/](trial/)).

## How it is built

| Part | Content | Why |
|---|---|---|
| System rules 1, 8 | Use only the given source pages; quote one passage word for word; never set status, ID or author | Grounding (the Bloom-generation paper names course grounding as missing work); IDs and status belong to the system and the experts |
| System rule 2 + `variety_rules` | MSA or Egyptian Arabic, English terms allowed | Requirements proposal (language) |
| System rule 3 | One question per item, no hints | Blueprint: one question per turn |
| System rule 4 + `bloom_guide` | The requested level with a definition and typical Arabic verbs; "think about the level, do not write your reasoning" | Scaria et al. (AIED 2024): only ~66% of generated questions hit the intended level; the best prompt (definitions + examples + reasoning) reached 73% skill match. We keep the reasoning internal because the output must be items only |
| User: example | One bank item at the nearest level from **another** outcome | Paper: expert examples improve level match; a different outcome avoids copying the topic |
| User: source pages | The whole lecture unit with its `##` headings | The model must cite the heading exactly; `generate.py` checks the quote is in that section |
| Rules 5–7 | 2–4 expected points with weights summing to 1, 1–2 follow-ups, rubric criteria C1–C4 with a focus | The guide's schema fields; the rubric is AI201-ORAL-RUBRIC-v0 |
| Output | `{"items": [...]}`, exactly *n* items, no prose or fences | Parsed by code; a fence is tolerated but noted |

## What the code does after the model answers (`generate.py`)

1. Parses the JSON (notes any code fence or `<think>` block).
2. For each item: rejects keys outside the model-owned set; adds `item_id` (cell + next free number across the
   bank, examples and trials), `blueprint_cell` from the syllabus, `status: draft`, `author` (model ID + prompt
   version), `item_version 0.1.0`, `created_at`.
3. Rejects the item if: it cites a document that is not the cell's lecture unit; the quote is not word for word
   in the cited section; the schema or content rules fail; it would not be a valid contract #4 item.
4. Writes accepted items, the raw response and `trial-report.json` (harness results format, component
   `question_generation`; `items_approved` is always 0).

## Trial (2 blueprint cells)

| Cell | Variety | Items returned | Accepted | Report |
|---|---|---|---|---|
| AI201-LO03-B4 (Analyze, informed search) | Egyptian | 3 | 3 (0022–0024) | [trial-report.json](trial/AI201-LO03-B4/trial-report.json) |
| AI201-LO05-B5 (Evaluate, supervised learning) | MSA | 3 | 3 (0025–0027) | [trial-report.json](trial/AI201-LO05-B5/trial-report.json) |

**Who wrote the trial items, honestly:** the Spark is not available before January, so the trial responses were
produced by running this exact prompt with **Claude Opus 5.5 in the development session** (recorded in every
item's `author.id`). They are not the output of a candidate interviewer model. The pipeline checks (JSON,
schema, verbatim citation, contract #4) ran on them for real. **On Wednesday 13 Jan** re-run both cells on
Spark 1 with the model chosen in the benchmark:

```bash
python models/qgen/generate.py --cell AI201-LO03-B4 --n 3 --variety ar-EG --base-url http://127.0.0.1:8000/v1 --model <chosen model> --out-dir models/qgen/trial-spark1/AI201-LO03-B4
python models/qgen/generate.py --cell AI201-LO05-B5 --n 3 --variety msa   --base-url http://127.0.0.1:8000/v1 --model <chosen model> --out-dir models/qgen/trial-spark1/AI201-LO05-B5
```

None of the trial items is approved. The experts check each one's Bloom level as well as its content: the paper
shows that an LLM's level is often off, and an LLM judge cannot certify it.
