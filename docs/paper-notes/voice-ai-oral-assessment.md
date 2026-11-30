# Scalable and Personalized Oral Assessments Using Voice AI

**Authors:** Panos Ipeirotis, Konstantinos Rizakos (NYU Stern) · **Source:** arXiv:2603.18221 (2026); authors' version of a *Communications of the ACM* article · **Read by:** all four

## What it is
A deployed voice-AI oral exam ("Viva") for an NYU Stern course (AI/ML Product Management), run on ElevenLabs
Conversational AI, used with two cohorts (Fall 2025: 36 students; Spring 2026: 37).

## Method
- **Chained single-purpose agents:** authentication (later replaced by personalised exam links) → project discussion
  (questions about the student's own capstone) → case discussion (one case from a library of eight). ≈30 minutes.
- **Grading council:** three LLMs from different families (Claude as chair, Gemini, GPT-5) score five dimensions 0–4
  with transcript evidence; in round 2 each sees the others' outputs and may revise; the chair writes the final grade.
- **Human audit trigger** when graders disagree beyond set thresholds (≈3% of Spring exams).

## Key numbers
- Inter-rater reliability (Krippendorff's α) rose after deliberation: 0.52 → 0.86 (Fall), 0.65 → 0.90 (Spring).
- One model (Gemini) was the lenient outlier (≈ +3.25 points before deliberation in Fall).
- Grading cost ≈ $0.29–0.96 per exam; ≈ $3.40 per 30-minute exam overall planning figure.
- "Question stacking" (several questions in one turn) fell from 31% to 11% of agent turns after a **code-level validator** was added.
- LLM chose the same case 6 of 7 times when asked to "pick randomly" → randomisation moved into code.
- 70% / 66% of students said it tested their real understanding; 83% / 63% found it more stressful than written exams.

## Limits
Agreement between AI graders is not validity against expert grading (no blinded expert regrading); one course, one
institution; no fairness analysis by subgroup; **speech-recognition error was not measured**; English only.

## What we take for the AI Examiner
1. Enforce rules in code, not prompts: one question per turn (our harness metric `question_stacking_rate`), item
   selection by seeded random in code (see [oral-exam-blueprint](../../course/AI201/oral-exam-blueprint.md)).
2. Grade with a multi-model council + deliberation + human review of disagreements → contract #2 has `council` and `flags`.
3. Fill their gap: measure WER on Egyptian Arabic and per-group fairness, and validate against two human examiners (exit item 4).
4. Voice choice matters for stress: use a calm voice and offer a practice session.
