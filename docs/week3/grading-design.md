# Grading design (Week 3)

**Status: DRAFT for Jana Alaa, the tech lead and the subject experts.** No grading model has been run. The numbers below
come from a synthetic example. The AI grade is advice; human examiners decide the mark (requirements R7, proposed).

## From an answer to a grade

1. Take the student turns that answer one item from the session record.
2. Each council member scores C1 to C4 alone, 0 to 4, and quotes the student's words for each score.
3. The council discusses the differences and agrees one score per criterion. The independent scores are kept.
4. Code checks the record and calculates the totals, the confidence and the review flags.
5. An examiner accepts, changes or rejects the grade.

## What each criterion must carry

| Criterion | Weight | Score is based on | Evidence quote | Confidence |
|---|---|---|---|---|
| C1 Correctness | 40% | `expected_answer_points` of the item. A missing required point caps the score at 2 | Words that state the point | Same formula for all four |
| C2 Reasoning | 30% | Why and how, including the follow-up answer | Words that give the reason | |
| C3 Terminology | 20% | Terms used correctly, Arabic or English | The term in its sentence | |
| C4 Communication | 10% | Whether the answer is clear and ordered, never the dialect | A sentence that shows it | |

The code rejects a quote that is not in the student's transcript. It ignores differences in diacritics, alef forms and
punctuation only.

## Calculations

| Value | Rule | Status |
|---|---|---|
| `total.score` | C1 + C2 + C3 + C4, out of 16 | As in v0 |
| `weighted_score` | (0.4×C1 + 0.3×C2 + 0.2×C3 + 0.1×C4) / 4 | Proposed as the advisory mark |
| Criterion confidence | (1 − score difference between graders / 4) × lowest recognition confidence of the quoted turns | Proposed |
| Record confidence | Lowest of the four criterion confidences | Proposed |
| `needs_human_review` | Graders differ by more than 1 point on any criterion | Rubric rule |
| `low_asr_confidence` | A quoted turn is below 0.6 | 0.6 is a placeholder until real recordings are measured |

This confidence shows agreement and audio quality. It is **not** the probability that the grade is right. That needs
expert grades to compare with.

## Synthetic example

[Proposed v1 record](../contracts/proposals/grade_record.v1.proposal.example.json), based on the synthetic
[session record](../../contracts/examples/session_record.v0.example.json):

| | Grader 1 | Grader 2 | Agreed | Recognition confidence | Criterion confidence |
|---|---|---|---|---|---|
| C1 | 4 | 4 | 4 | 0.88 | 0.88 |
| C2 | 3 | 3 | 3 | 0.91 | 0.91 |
| C3 | 3 | 4 | 3 | 0.88 | 0.75 × 0.88 = 0.66 |
| C4 | 3 | 3 | 3 | 0.88 | 0.88 |

Total 13/16, weighted score 0.85, record confidence 0.66, no review flag because no difference is above 1.

```bash
cd eval
python -m harness.grade_checks --grade ../docs/contracts/proposals/grade_record.v1.proposal.example.json \
    --session ../contracts/examples/session_record.v0.example.json
```

## Proposed changes to the grade record

[Proposed v1 schema](../contracts/proposals/grade_record.v1.proposal.schema.json). **`contracts/` is unchanged** until the
tech lead approves and both leads sign.

| ID | Change | Reason |
|---|---|---|
| G1 | At least one quote per criterion, unless the flag is `no_answer` | Rubric rule 2 |
| G2 | New `weighted_score`; `total` stays unweighted | One mark for both teams |
| G3 | `confidence` per criterion | Shows which criterion is uncertain |
| G4 | Keep the flag name `council_disagreement` | No change to the schema |
| G5 | Optional `prompt_version` per council member | Traceability |
| G6 | `human_review.decision`: accepted, changed or rejected | Records what the examiner decided |
| G7 (new) | `criteria_scores` per council member | Without it, the review flag and the confidence cannot be checked |
| Other | C1-style criterion IDs, scores 0 to 4, and an item ID for item grades | Closes gaps found in the [Week 2 review](../contracts/student2-review-notes.md) |

## Evaluation inputs, measures and pass marks

For the tech lead, who owns the evaluation harness decision.

| Measure in the harness | Input | Ready? | Pass mark |
|---|---|---|---|
| `wer` | Student turns and hand transcripts | Code ready, no checked transcripts yet | OPEN |
| `grade_agreement` | Council grades and expert grades | Code ready, no expert grades yet | OPEN |
| `question_stacking_rate` | Examiner turns | Code ready | OPEN (target 0 in the harness README) |
| `llm_ttft` | Turn latency | Code ready, no real sessions yet | OPEN |

- **The eight pass marks are not listed in any document the team has** (requirements Q1). The sponsor or tech lead must
  supply them. No value is suggested here.
- `grade_agreement` uses the unweighted total today. If G2 is approved, it should use `weighted_score`.
- Expert grades carry only a total today. Agreement per criterion needs proposal E4.

## Decisions needed

| # | Decision | Owner |
|---|---|---|
| 1 | Approve or change G1 to G7 | Tech lead and both leads |
| 2 | Weights, and the C1 question in the [rubric draft](rubric-draft.md) | Subject experts |
| 3 | The eight pass marks | Sponsor / tech lead |
| 4 | The 0.6 recognition threshold, after the first 10 transcripts | Student 2 proposes, tech lead decides |
