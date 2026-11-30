# QwenCleo-ASR

**Author:** Mohammed Aly · **Source:** Hugging Face model `mohammedaly22/QwenCleo-ASR` and PyPI package `qwencleo-asr` (v0.2.x, June 2026) · **Read by:** Student 2

## What it is
An open speech-recognition model for **Egyptian Arabic and Arabic–English code-switching**, fine-tuned from
Qwen3-ASR-1.7B on "hundreds of hours" of Egyptian podcast speech. Licence: Apache-2.0 (training-data licence not stated).

## Key numbers (self-reported, on the author's Egyptian + code-switching test set of 3,699 utterances)
| Model | WER | CER |
|---|---|---|
| QwenCleo-ASR | 19.85% | 10.52% |
| Qwen3-ASR-1.7B (base) | 41.51% | 20.86% |
| Whisper large-v3 | 63.94% | 39.76% |
| Whisper large-v3-turbo | 73.83% | – |

## Limits
Self-reported on a test set that is not described as public; no paper or independent benchmark yet; very new.
Streaming needs a vLLM nightly build and an Ampere-or-newer GPU.

## What we take for the AI Examiner
1. It targets exactly our case (Egyptian Arabic with English technical terms), so it is the first alternative to test after the faster-whisper baseline.
2. Treat its numbers as claims until we measure it on our own recordings with our own normalisation (harness WER).
3. Small (1.7B) → could run beside the LLM on a Spark; check memory and latency in the serving numbers.
