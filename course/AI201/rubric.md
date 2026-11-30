# AI201 oral-exam rubric (v0)

`rubric_id: AI201-ORAL-RUBRIC-v0` · machine-readable copy: [rubric.json](rubric.json)

Each question item is scored on four criteria, 0–4 each. Item score = weighted sum, scaled to the item's marks.

| Criterion | Weight | 0 | 2 | 4 |
|---|---|---|---|---|
| **C1 Correctness** | 40% | No answer or wrong | Partly correct; misses a required point | Fully correct, all required points |
| **C2 Reasoning and justification** | 30% | No reasoning | Reasoning with gaps, or only after a follow-up | Clear, complete reasoning; handles a follow-up |
| **C3 Concepts and terminology** | 20% | Terms absent or misused | Mostly right, some confusion | Precise terms, links concepts |
| **C4 Communication** | 10% | Not understandable | Understandable with effort | Clear and well organised |

Levels 1 and 3 sit between the described levels (full wording in rubric.json).

## Rules for the grading council and human examiners
1. Grade the meaning, not the dialect. MSA, Egyptian Arabic and English technical terms are equally acceptable.
2. Every criterion score quotes the student's own words as evidence.
3. Do not penalise obvious speech-recognition errors; flag `low_asr_confidence` instead.
4. Use the item's `expected_answer_points`: a missing **required** point caps C1 at 2.
5. If two graders differ by more than 1 point on any criterion, flag `needs_human_review`.

## Worked example (item AI201-LO03-B4-0009)
Student: «مانهاتن أحسن لأنها دايمًا أكبر من أو تساوي عدد البلاطات الغلط، وكلهم مقبولين فمش بيبالغوا.»
- C1 = 4 (both admissible + dominance), C2 = 3 (no mention of fewer expansions), C3 = 3, C4 = 3.
- Weighted = 0.4×4 + 0.3×3 + 0.2×3 + 0.1×3 = 3.4 / 4 = 85%.
