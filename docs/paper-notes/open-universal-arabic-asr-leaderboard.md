# Open Universal Arabic ASR Leaderboard

**Authors:** Yingzhi Wang, Anas Alhmoud, Muhammad Alqurishi (Elm, KSA) · **Source:** arXiv:2412.13788 (2024); Interspeech 2025 · **Read by:** Student 2

## What it is
A benchmark that tests open Arabic speech-recognition models zero-shot on five multi-dialect test sets and ranks them by average WER.

## Method
Test sets: SADA (10 dialects incl. Egyptian), Common Voice 18.0, MASC clean and noisy, MGB-2. Text normalised before
WER: punctuation and diacritics removed, hamza/madda forms of alef unified; Latin letters kept (code-switching counts).

## Key numbers
| Model | Average WER (5 sets) | Egyptian (SADA) WER |
|---|---|---|
| NVIDIA Conformer-CTC-large (with LM) | 25.71% (best) | 40.97% (best) |
| Whisper large-v3 | 29.87% | 59.28% |
| Whisper large-v3-turbo | 33.30% | 63.01% |
| Whisper large-v2 | 34.04% | 48.44% |
Whisper large-v3 gets ≈28% WER on MSA but ≈59% on Egyptian: all models drop sharply on Egyptian and Gulf dialects.

## Limits
Some training data overlaps some test sets; dialects are imbalanced; models from 2024 (newer dialect models are not included).

## What we take for the AI Examiner
1. Expect a high first WER with faster-whisper large-v3 on Egyptian speech; the Week 1 number is a baseline, not a verdict.
2. We copied their normalisation into `eval/harness/text_norm.py` so our WER is comparable.
3. Week 2: compare a non-Whisper or dialect-tuned model (e.g. QwenCleo-ASR) on our own recorded test set.
