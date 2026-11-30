# Automated Educational Question Generation at Different Bloom's Skill Levels using LLMs

**Authors:** Nicy Scaria, Suma Dharani Chenna, Deepak Subramani · **Source:** AIED 2024 (LNAI 14830); arXiv:2408.04394 · **Read by:** Student 1

## What it is
A study of whether LLMs can write good questions at a *chosen* Bloom level, and whether an LLM can judge question quality like experts.

## Method
Five LLMs (Mistral-7B, Llama-2-70B, PaLM 2, GPT-3.5, GPT-4) × five prompt styles (from a simple instruction to
chain-of-thought + Bloom definitions + expert examples) for a graduate data-science course: 17 topics × 6 Bloom levels.
2,550 questions rated by two experts with a nine-item rubric; Gemini Pro also rated them as an automatic judge.

## Key numbers
- 78% of questions rated high quality; only ≈66% of those matched the *intended* Bloom level.
- Best prompt (chain-of-thought + skill definition + examples): 81% quality, 73% skill match; GPT-4 reached 96% quality.
- The LLM judge disagreed strongly with the experts (over-labelled questions as Apply/Analyze).
- Models struggled most with the "Create" level.

## Limits
Two experts, one domain, English only, no course material given to the models.

## What we take for the AI Examiner
1. Store the target Bloom level in every item (contract #4 `bloom_level`, item ID `-B<level>-`) and have experts check it.
2. Prompt with Bloom definitions and examples; do not trust an LLM to certify item quality → items start as `status: draft` until `expert_reviewed`.
3. Ground every question in course text (`source_passage`) — the paper names this as future work, and it matters more in Arabic.
