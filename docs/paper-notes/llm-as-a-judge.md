# Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena

**Authors:** Lianmin Zheng et al. (LMSYS) · **Source:** NeurIPS 2023 Datasets & Benchmarks; arXiv:2306.05685 · **Read by:** Student 2

## What it is
The paper that studied using a strong LLM (GPT-4) to grade other models' answers, and introduced MT-Bench
(80 multi-turn questions in 8 categories) and Chatbot Arena (crowd-sourced pairwise votes).

## Method
Three judging modes: pairwise comparison, single-answer grading (score 1–10), and reference-guided grading.
Agreement of the LLM judge with expert and crowd votes was measured.

## Key numbers
GPT-4 as judge agreed with humans **over 80%** of the time — about the same as humans agree with each other.

## Biases found (and fixes)
- **Position bias** – prefers the first answer → swap order and keep only consistent verdicts.
- **Verbosity bias** – prefers longer answers.
- **Self-enhancement bias** – may favour answers from its own model family → use judges from different families.
- **Weak at grading maths/reasoning** → give a reference answer (reference-guided) or chain-of-thought.

## What we take for the AI Examiner
1. Our grading is *single-answer grading with a reference*: give the judge the item's `expected_answer_points`.
2. Guard against verbosity bias in the rubric: a long answer is not a better answer (rubric C1 is about required points).
3. Mix model families in the council (contract #2 `council.members`) and measure agreement with human examiners — the harness metric `grade_agreement`.
