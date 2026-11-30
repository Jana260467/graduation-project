# Candidate interviewer models (Student 1)

Criteria from the Week 1 guide: open weights · speaks Arabic · served by vLLM · fits a **128 GB DGX Spark**
(unified memory, shared by weights, KV cache, the OS and later ASR/TTS — so we budget ≤ ~90 GB for one model).
Sizes are approximate weight memory (bf16 = 2 bytes per parameter). **Verify** every licence on the model card
before the pilot; "Arabic claims" are what the developer states, not our measurement — the Tuesday Arabic check is our measurement.

| # | Model (Hugging Face ID) | Size (params) | Weights memory | Licence | Fits 128 GB? | Arabic claims | vLLM |
|---|---|---|---|---|---|---|---|
| 1 | `Qwen/Qwen3-32B` | 32.8 B dense | ≈ 66 GB bf16 | Apache-2.0 | Yes | Arabic is among the 100+ languages Qwen3 lists | Yes |
| 2 | `Qwen/Qwen3-30B-A3B` | 30.5 B MoE (3.3 B active) | ≈ 61 GB bf16 | Apache-2.0 | Yes, fast decoding | Same family as #1 | Yes |
| 3 | `google/gemma-3-27b-it` | 27 B dense | ≈ 54 GB bf16 | Gemma Terms of Use | Yes | 140+ languages stated | Yes |
| 4 | `inceptionai/jais-family-30b-16k-chat` | 30 B dense | ≈ 60 GB bf16 | Apache-2.0 (check card) | Yes | Arabic-English bilingual model, Arabic-centric training | Yes (Jais architecture) — confirm on our vLLM version |
| 5 | `ALLaM-AI/ALLaM-7B-Instruct-preview` | 7 B dense | ≈ 14 GB bf16 | Check card | Yes, lots of room | Arabic-first model (Saudi SDAIA/HUMAIN) | Yes (Llama-style) |
| 6 | `openai/gpt-oss-120b` | 117 B MoE (5.1 B active) | ≈ 65 GB (MXFP4) | Apache-2.0 | Yes | Multilingual; Arabic not a headline claim | Yes; NVIDIA has a DGX Spark playbook for it |
| 7 | `meta-llama/Llama-3.3-70B-Instruct` | 70 B dense | ≈ 141 GB bf16 / ≈ 71 GB FP8 | Llama 3.3 Community Licence | Only FP8/4-bit | Arabic is **not** in its 8 officially supported languages | Yes |
| 8 | `CohereLabs/c4ai-command-r7b-arabic-02-2025` | 7 B dense | ≈ 16 GB bf16 | CC-BY-NC 4.0 (non-commercial) | Yes | Built for Arabic (MSA) and English | Yes |

## Proposal for the Tuesday Arabic check (2–3 models)
1. **Qwen3-32B** – strong general reasoning and instruction following, permissive licence; default model for serving numbers.
2. **Gemma 3 27B it** – different family (useful later as a second grader in the council), smaller and fast.
3. **Jais 30B chat** – Arabic-native baseline to see whether Arabic-specific training beats general multilingual models on Egyptian Arabic.

Stretch: gpt-oss-120b if time allows (large MoE, still fast). Not first choices: Llama 3.3 70B (Arabic not officially
supported, needs quantisation), Command R7B Arabic (non-commercial licence), ALLaM 7B (small; keep as a fallback).

The check itself: `eval/arabic_check/` (10 Arabic prompts: MSA + Egyptian, question generation, follow-up, grading,
tone, code-switching). The expert rates fluency, correctness, dialect fit and instruction following 1–5.

**Reviewed by Team 1 on:** ____ · **Decision:** ____
