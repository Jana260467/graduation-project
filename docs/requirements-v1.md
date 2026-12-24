# AI Examiner — Requirements v1 (exam format)

**Document status: DRAFT FOR THE WORKSHOP — NOT APPROVED.**
Workshop: Sunday 10 January 2027 (2 h, chaired by the tech lead). Signing: Thursday 14 January 2027.
Editor: Student 2 · Owner: Tech lead · Sources: Week 2 guide slide 7 (decisions to settle), Week 1 charter,
`course/AI201/oral-exam-blueprint.md`, `course/AI201/rubric.json`, `docs/consent-form.md`.

## How to read this document

| Status | Meaning |
|---|---|
| **PROPOSED** | The team's proposal, taken from an existing project document. Not yet decided by anyone. |
| **CONFIRMED** | Decided in the workshop (or by the TL by Tuesday 12 Jan); the decision owner and date are filled in. |
| **OPEN** | Not settled. Has an owner and a date by which it must be decided. |

Rules for the editor: change a row to CONFIRMED only with the decision owner's name/role and the date it was
decided in the room. Never fill a value the room did not decide. Values in square brackets `[__]` are blanks
the guide leaves for the room. Anything still OPEN after Sunday is decided by the TL by Tuesday 12 January (guide slide 15).

---

## 1. Exam format decisions (guide slide 7)

| # | Decision | Options in the guide | Proposal (source) | Decision owner | Decide by | Status | Decided value and date |
|---|---|---|---|---|---|---|---|
| R1 | Session length | `[__]` minutes; warm-up, core, close | 15 minutes, hard stop at 17 minutes; greeting and format (≈1 min) → 4 items → close (blueprint; Week 1 charter "15-minute exams") | Tech lead with experts | Sun 10 Jan | PROPOSED | |
| R2 | Questions per session | `[__]` to `[__]`, adaptive | 4 main items, at most 1 follow-up each; one question per turn; item selection in code, seeded random, not by the LLM (blueprint) | Tech lead with experts | Sun 10 Jan | PROPOSED | |
| R3 | Bloom mix per session | — | 1 item at level 1–2, 2 items at level 3–4, 1 item at level 4–6; 4 different learning outcomes (blueprint) | Experts (rubric owners) | Sun 10 Jan | PROPOSED | |
| R4 | Language | Arabic, English, or mixed per item | Arabic: Modern Standard or Egyptian; English technical terms allowed; the examiner speaks Arabic; grading judges meaning, not dialect (blueprint; rubric rule 1) | Experts | Sun 10 Jan | PROPOSED | |
| R5 | Rubric criteria | C1–C`[__]` | C1 Correctness 40% · C2 Reasoning and justification 30% · C3 Use of concepts and terminology 20% · C4 Communication 10% (`rubric.json`, AI201-ORAL-RUBRIC-v0) | Experts (rubric owners) | Sun 10 Jan | PROPOSED | |
| R6 | Scoring scale | 0–4 | 0–4 per criterion, per question item; every score quotes the student's words as evidence (`rubric.json`) | Experts | Sun 10 Jan | PROPOSED | |
| R7 | Final mark | Examiners decide; AI grade is advice | The AI grade is advice only. Human examiners decide every mark and double-mark every session (Week 2 guide notes; Week 1 charter) | Sponsor | Sun 10 Jan | PROPOSED | |
| R8 | Pass marks | From the 20-week plan; confirm | **No value proposed.** The "eight pass marks" are referenced in the Week 1 guide and charter but are not listed in any document the team has | Sponsor / tech lead | Tue 12 Jan | OPEN | |
| R9 | Accommodations: extra time | Extra time | Extra time on request (amount to decide); slower examiner pace (Week 1 guide slide 14) | Tech lead with DPO | Sun 10 Jan | PROPOSED (amount OPEN) | |
| R10 | Accommodations: text fallback | Text fallback | A text option when speaking is not possible (Week 1 guide slide 14); how it is delivered is decided with Team 2 | Tech lead | Sun 10 Jan | PROPOSED | |
| R11 | Human-only exam | — | A candidate can ask for an exam with people only, without penalty (Week 1 guide slide 14; Week 2 guide slide 14) | DPO | Sun 10 Jan | PROPOSED | |
| R12 | Practice and repetition | — | A practice session before the real one; the candidate may ask for a question to be repeated (blueprint; Week 1 guide slide 14) | Tech lead | Sun 10 Jan | PROPOSED | |
| R13 | Appeal | — | Appeal a grade through a named contact (Week 1 guide slide 14) | DPO / sponsor | Sun 10 Jan | PROPOSED (contact OPEN) | |
| R14 | AI disclosure | — | The candidate is told plainly that an AI asks the questions and that examiners decide the mark (Week 2 guide slide 14) | DPO | Tue 12 Jan (DPO draft) | PROPOSED | |

## 2. Out of scope (guide slide 7 and Week 1 charter)

| # | Out of scope | Source | Status |
|---|---|---|---|
| O1 | No proctoring | Week 2 guide slide 7 | PROPOSED |
| O2 | No face analysis | Week 2 guide slide 7 | PROPOSED |
| O3 | No identity checks | Week 1 guide (charter) | PROPOSED |
| O4 | No high-stakes exams: the pilot is low stakes | Week 1 guide (charter) | PROPOSED |
| O5 | One course only (AI201) | Week 1 guide (charter); course shortlist | PROPOSED |
| O6 | No cloud calls: all models run on site | Week 1 guide (charter) | PROPOSED |

## 3. Speech requirements that follow from the format (input from Student 2)

| # | Requirement | Why | Status |
|---|---|---|---|
| S1 | Speech recognition must handle MSA, Egyptian Arabic and English technical terms in one answer | R4 | PROPOSED |
| S2 | Speech test set: 30 speakers, about 10 minutes each, mixed gender, age and dialect (Cairo, Delta, Upper Egypt); 10 in Week 2 | Week 2 guide slide 10 | CONFIRMED BY THE GUIDE (target, not yet achieved) |
| S3 | A low recognition confidence is flagged for human review (`low_asr_confidence`) and never lowers the student's grade | Rubric rule 3 | PROPOSED |
| S4 | Speech and transcripts stay on site; retention set by the DPO | Week 1 charter; data inventory | PROPOSED (retention OPEN) |

## 4. Open questions

| # | Question | Owner | Answer by | Status |
|---|---|---|---|---|
| Q1 | What are the eight pass marks and their values? | Sponsor / tech lead | Tue 12 Jan | OPEN |
| Q2 | How much extra time is an accommodation (e.g. +25%)? | Tech lead with DPO | Tue 12 Jan | OPEN |
| Q3 | How is the text fallback delivered (typed answers in the same session)? | Tech lead with Team 2 | Tue 12 Jan | OPEN |
| Q4 | Does the item level use Bloom 1–6 (our blueprint) or "level 1–4" (Week 2 guide item draft)? | Experts, Student 1 | Mon 11 Jan (contracts review) | OPEN |
| Q5 | Retention period for exam audio and for the speech test set | DPO | Tue 12 Jan | OPEN |
| Q6 | Who is the named appeal contact? | Sponsor | Thu 14 Jan | OPEN |
| `[__]` | Questions raised in the workshop | | | |

## 5. Workshop record

| Item | Value |
|---|---|
| Date and time | `[__]` |
| Chair | Tech lead `[name or role]` |
| Present | `[roles: TL, Team 1 lead, Team 2 lead, experts, examiner; DPO for the last 30 min]` |
| Notes taken by | Student 2 |
| Decisions changed after Sunday (TL, by Tuesday) | `[__]` |

## 6. Approval

Signatures are collected on paper or by email on Thursday 14 January 2027. Scans stay on site; only the
reference goes here. **No one has signed this document yet.**

| Role | Name | Decision (approve / approve with changes / reject) | Date | Signature reference |
|---|---|---|---|---|
| Project sponsor | | | | PENDING |
| Team 1 lead (Student 1) | | | | PENDING |
| Team 2 lead (Student 3) | | | | PENDING |

## Change history

| Version | Date | Change | By |
|---|---|---|---|
| v1-draft-0 | 13 Dec 2026 | Proposals pre-filled from existing project documents for the workshop | Student 2 |
