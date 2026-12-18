# Course documentation — AI201 Introduction to Artificial Intelligence

This document answers: which course the AI Examiner is built on, which files it uses, where the learning
objectives come from, and how every exam question is tied to an objective and to the course text.
The organised material is in [course_materials/](course_materials/README.md).

## 1. The course

| | |
|---|---|
| **Course** | AI201 – Introduction to Artificial Intelligence (3 credits, Year 2, CS/AI programmes) |
| **Oral exam language** | Arabic (MSA or Egyptian Arabic); English technical terms allowed |
| **Textbook** | Russell & Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson 2020 (AIMA, ISBN 978-0-13-461099-3). Chapter numbers and titles used by each unit are verified in [sources.md](course_materials/05_sources_references/sources.md) |
| **Package in the repository** | [`course/AI201/`](course/AI201/README.md) — 35 files |
| **Chosen** | 30 Nov 2026, from three candidates scored on seven criteria: AI201 4.55, CS214 Data Structures 4.00, IS331 Database Systems 3.20 ([docs/course-shortlist.md](docs/course-shortlist.md)). Recorded at kick-off by the tech lead (Week 1 exit item 3) |

### Where the course came from (be precise about this in the discussion)

There were **no course files from an instructor** at the start. The project owner asked, on 30 Nov 2026, to
choose an AI course and to produce its learning objectives and materials. The package in `course/AI201/` was
then written for the project in Week 1 (commit `9328d1d`, PR #1), with AI assistance, following the chapter
structure of AIMA 4th ed. So:

* it **is** the original course used from the beginning of this project — every question, prompt and test is
  built on it;
* it is **not** (yet) an official course outline from the university, and it **has not been checked by a subject
  expert**;
* the Week 2 guide asks the experts to hand over their real syllabus, notes, slides and past exams with model
  answers into `docs/course/` (Student 4, Tue 12 Jan). Those will become the authoritative source.

Nothing was invented to fill gaps: there are no slides, PDFs, past exams or model answers in the repository,
because none exist yet.

## 2. Course files used

| File | Used by |
|---|---|
| [syllabus.md](course/AI201/syllabus.md) | Learning objectives (parsed by `models/qgen/course.py`), schedule, assessment |
| [lectures/01…07](course/AI201/lectures/) — 7 units, 43 sections | Source passages of all 21 bank items, all 30 benchmark prompts and all generated items; the "source pages" given to the generation prompt |
| [question_bank/](course/AI201/question_bank/INDEX.md) — 21 items | Interviewer (exam questions), benchmark prompts (all 21 bank items are asked or followed up in at least one benchmark prompt), style examples in the generation prompt |
| [rubric.json](course/AI201/rubric.json) | Rubric criteria C1–C4 named in every item schema v0 item; grading council |
| [oral-exam-blueprint.md](course/AI201/oral-exam-blueprint.md) | Session format (4 items, Bloom mix) — proposal for the requirements workshop |
| [glossary-ar-en.md](course/AI201/glossary-ar-en.md) | Speech-recognition hot-words and examiner vocabulary |

Full inventory with SHA-256: [course_materials/01_original_course_files/FILE_INVENTORY.md](course_materials/01_original_course_files/FILE_INVENTORY.md).
Outline with every section: [course_materials/02_course_outline/course-outline.md](course_materials/02_course_outline/course-outline.md).

## 3. Learning objectives

Source of every objective: the *Learning outcomes* table of [syllabus.md](course/AI201/syllabus.md). Each
objective belongs to one unit, whose AIMA chapters are listed. ("Learning outcome" and "learning objective" mean
the same here; the files use LO.)

| ID | Learning objective | Highest Bloom | Unit / lecture file | AIMA |
|---|---|---|---|---|
| LO01 | Describe intelligent agents with PEAS and classify task environments | 2 Understand | 1 · 01-intelligent-agents.md | Ch. 1–2 |
| LO02 | Formulate problems as state-space search and apply uninformed search (BFS, DFS, UCS, IDS) | 3 Apply | 2 · 02-uninformed-search.md | Ch. 3.1–3.4 |
| LO03 | Apply informed search (greedy best-first, A*) and analyse heuristics for admissibility and consistency | 4 Analyze | 3 · 03-informed-search.md | Ch. 3.5–3.6 |
| LO04 | Apply probability, Bayes' rule and naive Bayes to reason under uncertainty | 3 Apply | 4 · 04-uncertainty-bayes.md | Ch. 12 (20.2) |
| LO05 | Train, evaluate and compare supervised learning models; diagnose over- and under-fitting | 5 Evaluate | 5 · 05-supervised-learning.md | Ch. 19.1–19.4, 19.7 |
| LO06 | Explain how neural networks learn (perceptron, activation, loss, gradient descent, back-propagation) | 4 Analyze | 6 · 06-neural-networks.md | Ch. 21.1–21.4 |
| LO07 | Evaluate ethical risks of an AI system (bias, fairness, privacy, accountability) and propose mitigations | 6 Create | 7 · 07-ai-ethics.md | Ch. 27 |

Machine-readable: [learning_objectives.json](course_materials/03_learning_objectives/learning_objectives.json).
**How they were extracted:** `course_materials/build_lo_mapping.py` calls `models/qgen/course.py`, which parses
the syllabus table row by row (ID, text, highest Bloom level, unit) and the `# Unit n` heading, `Reading:` line
and `##` sections of each lecture file. Nothing is typed by hand, and `--check` (run by the tests) fails if the
generated files no longer match the course.

## 4. Mapping: material → objective → questions

Full table with every item and prompt: [course_materials/04_lo_mapping/lo-mapping.md](course_materials/04_lo_mapping/lo-mapping.md).

| LO | Unit | Bank items | Benchmark prompts | Blueprint cells | Generated / schema items |
|---|---|---|---|---|---|
| LO01 | 1 | 3 | 4 | 2 | 0 |
| LO02 | 2 | 3 | 5 | 3 | 1 (example) |
| LO03 | 3 | 3 | 5 | 4 | 3 (trial) |
| LO04 | 4 | 3 | 4 | 3 | 0 |
| LO05 | 5 | 3 | 4 | 5 | 3 (trial) |
| LO06 | 6 | 3 | 4 | 4 | 1 (example) |
| LO07 | 7 | 3 | 4 | 6 | 0 |

### How a question is tied to an objective and to the course text

1. **ID.** Every item ID says its objective and level: `AI201-LO03-B4-0009` = course AI201, objective LO03,
   Bloom level 4, number 0009.
2. **Blueprint cell.** In item schema v0 every item names its cell (`AI201-LO03-B4`): one objective × one Bloom
   level. Cells exist only up to the objective's highest level in the syllabus (27 cells).
3. **Source passage.** Every item quotes a passage of the lecture unit of its objective, with the section heading
   (`§3.4 Designing heuristics (8-puzzle)`). Code checks that the quote is **word for word** in that section
   (`models/qgen/course.py: quote_in_section`). Benchmark prompts carry the same kind of quote.
4. **Generation.** The generation prompt gets *one* cell and *only* the lecture unit of that objective as source
   pages. The code assigns the ID from the cell, rejects any item whose quote is not in the cited section or that
   cites another document, and saves everything as `draft` — only an expert can approve.
5. **Grading.** Each item lists expected points and the rubric criteria (C1–C4) it is mainly graded on, so the
   grade can be traced back to the objective.

## 5. Missing or unverified information

| What | Status | Who resolves it |
|---|---|---|
| Experts' original syllabus, notes, slides, past exams with model answers | Missing — handover due Tue 12 Jan into `docs/course/` | Experts (SME), filed by Student 4 |
| Whether AI201 is the real university course (code, credits, schedule) | Unverified | TL / experts (plan question 7) |
| 4 bank items above their objective's highest Bloom level (LO01-B3-0002, LO01-B4-0003, LO02-B4-0006, LO04-B4-0012) | Inconsistency between syllabus and bank | Experts: raise the outcome level or move the item |
| All 21 bank items and the 6 trial items | `draft`, never expert-reviewed | Experts |
| Item ID format (ours `AI201-LO03-B4-0009` vs the guide's `BLM-3-017`) and level scale (Bloom 1–6 vs "level 1–4") | Open | TL (Monday contracts review, plan question 4) |
| Pass marks | Not in any document | Instructor (plan question 8) |
| AIMA textbook | Copyrighted, not in the repository; chapter titles verified, section numbers not | Library copy |

Week 2 correction: 14 bank items had a paraphrased `source_passage` (or a heading that does not exist); they now
quote their section word for word (item version 0.1.1), and a test keeps it that way.
