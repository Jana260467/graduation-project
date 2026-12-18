# Sources and references

## Course sources

| Source | Used for | Status |
|---|---|---|
| S. Russell & P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020 (AIMA). Chapters 1–2, 3, 12, 19, 20.2, 21, 27 | Main textbook named in the syllabus; the order of units, the chapter numbers in the schedule and some worked numbers (8-puzzle node counts) follow it | Copyrighted — not included in the repository. The library copy is the reference |
| AIMA Python code, github.com/aimacode/aima-python | Named in the syllabus as free supporting code for the labs | Not copied into the repository |
| scikit-learn user guide (scikit-learn.org) | Named in the syllabus for the Unit 5–6 labs | Not copied |
| AI201 lecture notes, `course/AI201/lectures/` (7 units) | Source passage of every question item, benchmark prompt and generated item | In the repository; written for the project in Week 1 |
| Experts' syllabus, notes, slides and past exams with model answers | The guide's course handover into `docs/course/` (Week 2, Tuesday) | **Missing** — not handed over yet |

## Educational frameworks

| Source | Used for |
|---|---|
| Bloom's taxonomy, revised (Anderson & Krathwohl, 2001): remember, understand, apply, analyze, evaluate, create | Bloom level of every outcome and item (`-B<level>-` in item IDs), level definitions in the generation prompt |
| N. Scaria, S. D. Chenna, D. Subramani, "Automated Educational Question Generation at Different Bloom's Skill Levels using LLMs", AIED 2024, arXiv:2408.04394 ([note](../../docs/paper-notes/bloom-question-generation.md)) | Why the generation prompt gives level definitions and an example, why items stay `draft` until experts review them |
| P. Ipeirotis & K. Rizakos, "Scalable and Personalized Oral Assessments Using Voice AI" ([note](../../docs/paper-notes/voice-ai-oral-assessment.md)) | One question per turn; question-stacking check in the harness |

## Week 2 technical references (checked 18 Dec 2026)

| Source | Used for |
|---|---|
| vLLM docs, *Structured outputs* (docs.vllm.ai/en/stable/features/structured_outputs/) | Which request fields switch on guided decoding (`structured_outputs`, `response_format`; `guided_*` removed in v0.12) — the runner refuses them |
| vLLM docs, *Reasoning outputs* (docs.vllm.ai/en/stable/features/reasoning_outputs/) | Qwen3 thinking switched off per request with `chat_template_kwargs: {enable_thinking: false}`; reasoning arrives in `delta.reasoning` |

## Not verified

* Whether AI201 matches a real course at the university (name, code, credits, schedule). It was chosen and
  written for the project; the experts' handover will confirm or replace it.
* The Bloom levels in the syllabus versus the bank: 4 items are above their outcome's highest level (listed in
  [lo-mapping.md](../04_lo_mapping/lo-mapping.md)). The experts decide which side is right.
