# AI Examiner – project charter (exit item 1)

**Status:** draft for sponsor approval · **Sponsor:** ____ · **Tech lead:** ____ · **Approved on:** ____

## Problem
Written assignments no longer show what a student understands, because AI tools can write them. Oral exams show
understanding, but a lecturer cannot examine hundreds of students orally and grade consistently.

## Goal
Build and pilot an **AI oral examiner in Arabic** that talks to a student by voice for about 15 minutes, asks
grounded questions one at a time at the right difficulty (Bloom level), and proposes a rubric-based grade with
evidence — reviewed by human examiners. Pilot course: **AI201 Introduction to Artificial Intelligence**.

## Scope
**In:** Arabic speech recognition (Egyptian + MSA), interviewer LLM, question bank, grading council, voice server,
session records, evaluation harness, pilot with AI201 students, comparison with two human examiners.
**Out (this project):** official grades without human review, other courses, cloud services for student data, mobile apps.

## Deliverables
1. Working examiner running on two on-site DGX Sparks. 2. AI201 question bank and rubric. 3. Speech test set (≈5 h)
and WER results. 4. Pilot results: agreement with human examiners, student survey. 5. Final report and demo.

## Success measures
| Measure | Target |
|---|---|
| Grade agreement with human examiners (mean absolute difference, 0–1 scale) | ≤ 0.10 |
| Speech recognition WER on our Egyptian test set | ≤ 25% |
| Examiner turns with more than one question | 0% |
| Response time (end of student speech → examiner starts speaking) | ≤ 2 s median |
| Students who say it tested their understanding | ≥ 70% |

## Team and governance
Two teams (see RACI): Team 1 Models (Students 1, 2), Team 2 Integration (Students 3, 4). Weekly review with the tech
lead; contracts change only through the tech lead; all work through GitHub pull requests.

## Constraints and risks
Data protection (voice is personal data → consent, on-site storage, DPO review) · dialect speech accuracy ·
hardware arrival · expert time for rubrics and grading · student anxiety (practice session, calm voice, human-only option).

**Sponsor signature:** ____ · **Date:** ____
