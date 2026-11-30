# LLM-Rubric: A Multidimensional, Calibrated Approach to Automated Evaluation of Natural Language Texts

**Authors:** Helia Hashemi, Jason Eisner, Corby Rosset, Benjamin Van Durme, Chris Kedzie · **Source:** ACL 2024 · **Read by:** Student 2

## What it is
A method that grades texts with a **rubric of questions** answered by an LLM, and then **calibrates** the LLM's
answers to predict what specific human judges would say.

## Method
1. A rubric = several multiple-choice questions about the text (e.g. naturalness, relevance, overall satisfaction).
2. For each question the LLM gives a **probability distribution** over the answer options (not just one answer).
3. A small feed-forward network combines all these distributions to predict each human judge's scores, with
   judge-specific and shared parameters (judges differ in strictness).

## Key numbers
On evaluating dialogue systems, it predicted human judges' overall satisfaction (1–4 scale) with RMSE below 0.5 —
about a twofold improvement over using the uncalibrated LLM answers directly (as reported by the authors).

## Limits
Needs some human-labelled data to train the calibration; evaluated on English dialogue texts.

## What we take for the AI Examiner
1. Grade per criterion, not one overall score → our rubric has C1–C4 and contract #2 stores per-criterion scores.
2. Keep the grader's confidence (contract #2 `confidence`) and use it to route sessions to human review.
3. Once the two human examiners grade pilot sessions, calibrate the council against them (Week 2+), using the harness's grade-agreement data.
