# Sources and references

## Course sources

| Source | Used for | Status |
|---|---|---|
| S. Russell & P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020 (AIMA). Chapters 1–2, 3, 12, 19, 20.2, 21, 27 | Main textbook named in the syllabus; the order of units, the chapter numbers in the schedule and some worked numbers (8-puzzle node counts) follow it | Copyrighted — not included in the repository. The library copy is the reference |
| AIMA Python code, github.com/aimacode/aima-python | Named in the syllabus as free supporting code for the labs | Not copied into the repository |
| scikit-learn user guide (scikit-learn.org) | Named in the syllabus for the Unit 5–6 labs | Not copied |
| AI201 lecture notes, `course/AI201/lectures/` (7 units) | Source passage of every question item, benchmark prompt and generated item | In the repository; written for the project in Week 1 |
| Experts' syllabus, notes, slides and past exams with model answers | The guide's course handover into `docs/course/` (Week 2, Tuesday) | **Missing** — not handed over yet |

## Textbook chapters used by AI201 (verified)

Chapter titles and first pages of AIMA 4th ed. (US edition, Pearson, ISBN 978-0-13-461099-3), checked on
18 Dec 2026 against the authors' site aima.cs.berkeley.edu and Pearson's catalogue page.

| Unit / LO | AIMA chapter (4th ed.) | Title | Starts p. |
|---|---|---|---|
| 1 / LO01 | 1, 2 | Introduction; Intelligent Agents | 1, 36 |
| 2–3 / LO02, LO03 | 3 | Solving Problems by Searching | 63 |
| 4 / LO04 | 12 (and 20 for naive Bayes learning) | Quantifying Uncertainty; Learning Probabilistic Models | 385, 721 |
| 5 / LO05 | 19 | Learning from Examples | 651 |
| 6 / LO06 | 21 | Deep Learning | 750 |
| 7 / LO07 | 27 | Philosophy, Ethics, and Safety of AI | 981 |

Chapter numbers and titles match the syllabus. The **section** numbers in the syllabus schedule (e.g. 3.5–3.6,
19.1–19.4) were not checked against the book: the authors' site lists subsections on a separate page. Check
them against the library copy (or the experts' syllabus) before quoting a section number in the discussion.
The Global Edition (ISBN 978-1-292-40113-3) may have different page numbers.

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

* AIMA section numbers in the syllabus schedule (chapter numbers and titles are verified, see above).

* Whether AI201 matches a real course at the university (name, code, credits, schedule). It was chosen and
  written for the project; the experts' handover will confirm or replace it.
* The Bloom levels in the syllabus versus the bank: 4 items are above their outcome's highest level (listed in
  [lo-mapping.md](../04_lo_mapping/lo-mapping.md)). The experts decide which side is right.

Sources for the chapter check: https://aima.cs.berkeley.edu/ ·
https://www.pearson.com/en-us/subject-catalog/p/Russell-Artificial-Intelligence-A-Modern-Approach-4th-Edition/P200000003500/9780134610993
