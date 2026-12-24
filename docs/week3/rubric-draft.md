# AI201 oral-exam rubric: draft for the subject experts (Week 3)

**Status: DRAFT, NOT REVIEWED BY A SUBJECT EXPERT.** Student 2 wrote the example answers below. They are synthetic, not
from a real student. Exit check 5 stays open until an expert fills in the review table.

Source: [`rubric.json`](../../course/AI201/rubric.json) (`AI201-ORAL-RUBRIC-v0`). Nothing in it was changed.

## Criteria and levels

Each question item gets a score from 0 to 4 on every criterion.

| Level | C1 Correctness (40%) | C2 Reasoning (30%) | C3 Terminology (20%) | C4 Communication (10%) |
|---|---|---|---|---|
| 0 | No answer or wrong | No reasoning | Terms absent or misused | Not understandable |
| 1 | Major errors, a fragment is right | Asserts without reasons | Several misused terms | Hard to follow |
| 2 | Partly correct; misses a required point | Some reasoning, gaps or only after prompting | Mostly right, some confusion | Understandable with effort |
| 3 | Correct; minor gap | Clear reasoning with a small gap | Correct terms, Arabic or English | Clear |
| 4 | Fully correct, covers all required points | Clear, complete reasoning; handles a follow-up | Precise terms and relates concepts | Clear and well organised |

Rules that always apply:

1. Grade the meaning, not the dialect. Egyptian Arabic, Modern Standard Arabic and English terms count the same.
2. Every score quotes the student's own words.
3. A missing **required** point caps C1 at 2.
4. A clear speech-recognition error is not the student's mistake. Flag `low_asr_confidence`.
5. Graders who differ by more than 1 point on a criterion trigger `needs_human_review`.

## One example answer per level

Item `AI201-LO03-B4-0009`: «في اللغز الثماني، ليه مجموع مسافات مانهاتن أفضل من عدد البلاطات في غير مكانها؟»

Expected points: **P1** both heuristics are admissible (required). **P2** Manhattan is at least as large for every state, so
it dominates (required). **P3** a dominating heuristic expands fewer nodes (optional).

| Level | Synthetic answer | C1 | C2 | C3 | C4 | Weighted | Why |
|---|---|---|---|---|---|---|---|
| 0 | «مش عارف، مش فاكر الموضوع ده.» | 0 | 0 | 0 | 0 | 0% | No answer. Flag `no_answer`, so C4 is 0 too |
| 1 | «مانهاتن أدق وخلاص، بيحسب المسافة.» | 1 | 1 | 1 | 2 | 27.5% | A right fragment, no reason, neither required point |
| 2 | «الاتنين مقبولين عشان مش بيبالغوا، بس مانهاتن أحسن عشان بيحسب الخطوات.» | 2 | 2 | 2 | 3 | 52.5% | P1 only. P2 is missing, so C1 is capped at 2 |
| 3 | «الاتنين مقبولين لأنهم مش بيبالغوا، ومانهاتن بيطلع أكبر من عدد البلاطات الغلط، فبيبقى أقرب للتكلفة الحقيقية.» | 3 | 3 | 3 | 3 | 75% | P1 and P2, but does not say that P2 holds for every state |
| 4 | «الاتنين admissible لأنهم جايين من تبسيط المسألة ومش بيبالغوا. ومانهاتن أكبر من أو يساوي عدد البلاطات الغلط في كل حالة، يعني dominates، فالـ A* بيوسّع عقد أقل.» | 4 | 4 | 4 | 4 | 100% | All three points, precise terms, linked in order |

## Questions for the expert

1. Are the four criteria and the 40/30/20/10 weights right?
2. Is each example answer at the right level? Please correct the answer or the score.
3. Should a correct answer without P3 get C1 = 3 or 4? The [worked example](../../course/AI201/rubric.md) gives 4 when both
   required points are complete, and this draft follows it.
4. After `no_answer`, should C4 be 0, as here, or not scored?
5. Is one example item enough, or does each learning outcome need its own?

## Expert review

| Reviewer role | Date | Decision (approve / change) | Changes asked for |
|---|---|---|---|
| | | PENDING | |
