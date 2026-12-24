# Original course files

## Where they are

The original course files are the AI201 course package in **[`course/AI201/`](../../course/AI201/README.md)**.
They stay in that one folder because the code reads them from there (the question bank, the lecture notes for
grounding, the rubric for grading, the syllabus for the learning objectives). Keeping a second copy here would
let the two drift apart. [FILE_INVENTORY.md](FILE_INVENTORY.md) lists every file with its size and SHA-256.

| Original file | What it is |
|---|---|
| [syllabus.md](../../course/AI201/syllabus.md) | Course description, the 7 learning outcomes with Bloom levels, 12-week schedule, assessment, textbook, policies |
| [lectures/01-intelligent-agents.md](../../course/AI201/lectures/01-intelligent-agents.md) … [07-ai-ethics.md](../../course/AI201/lectures/07-ai-ethics.md) | The 7 units of lecture notes. Every exam question and benchmark prompt quotes a passage from them |
| [question_bank/](../../course/AI201/question_bank/INDEX.md) | 21 oral-exam items (3 per outcome) in contract #4 format |
| [rubric.md](../../course/AI201/rubric.md) / [rubric.json](../../course/AI201/rubric.json) | Oral-exam rubric AI201-ORAL-RUBRIC-v0 (C1–C4, 0–4 scale) |
| [oral-exam-blueprint.md](../../course/AI201/oral-exam-blueprint.md) | How one 15-minute oral exam is assembled |
| [glossary-ar-en.md](../../course/AI201/glossary-ar-en.md) | Arabic–English term list (examiner and speech-recognition vocabulary) |

## Where they came from (provenance) — read this before the discussion

* **There were no instructor-supplied course files.** On 30 Nov 2026 the project owner asked to *choose* an AI
  course and to produce its learning objectives and materials. Three candidates were scored
  ([docs/course-shortlist.md](../../docs/course-shortlist.md)) and AI201 won (4.55 of 5).
* The package in `course/AI201/` was then **written for the project** (Week 1, PR #1, commit `9328d1d`), with
  AI assistance, following the structure and chapter numbering of the standard textbook **Russell & Norvig,
  *Artificial Intelligence: A Modern Approach*, 4th ed. (2020)**. The lecture notes are our own short notes, not
  copies of the book. Figures such as "A*(h₁) ≈ 227 nodes, A*(h₂) ≈ 73 nodes" are labelled in the notes as coming
  from AIMA.
* It is therefore **the original course of this project**, but it is **not yet an official university course
  and has not been checked by a subject expert.** The Week 2 guide asks the experts to hand over their own
  syllabus, notes, slides and past exams with model answers into `docs/course/` (Student 4 files them, Tue 12
  Jan). When that happens, the experts' files become the authoritative source and the package here is compared
  against them.
* No past exams or model answers exist in the repository, and no slides or PDFs. None were invented.

## Changes to the original files in Week 2

Student 1 corrected the `source_passage` of 14 of the 21 question items so that each quotes its lecture
section **word for word** (13 were paraphrased, one cited a heading that does not exist). Wording of questions
and expected points did not change; those items moved from version 0.1.0 to 0.1.1. A test now enforces
verbatim quotes. See [STUDENT_1_IMPLEMENTATION.md](../../STUDENT_1_IMPLEMENTATION.md).
