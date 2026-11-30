# AI201 oral exam blueprint (pilot)

| Setting | Value |
|---|---|
| Length | 15 minutes (hard stop at 17) |
| Language | Arabic (MSA or Egyptian); English technical terms allowed |
| Questions | 4 main items + up to 1 follow-up each; **one question per turn** |
| Coverage | 4 different learning outcomes, drawn in code (seeded random, not by the LLM) |
| Bloom mix | 1 item at level 1–2, 2 items at level 3–4, 1 item at level 4–6 |
| Grounding | Questions and follow-ups use only the item's `source_passage` and lecture notes |
| Grading | Rubric AI201-ORAL-RUBRIC-v0, grading council, human review of flagged sessions |
| Student rights | Practice session first; may ask for repetition; human-only exam on request |

## Session flow
1. Greeting, consent reminder, explain the format (≈1 min).
2. Item 1 (warm-up, Bloom 1–2) → optional follow-up.
3. Items 2–3 (Bloom 3–4) → follow-ups probe reasoning ("ليه؟", "إيه اللي يحصل لو…").
4. Item 4 (Bloom 4–6) → one follow-up.
5. Close: thank the student, no grade spoken.

## Selection algorithm (implemented in code, not prompts)
```
seed = hash(session_id)
outcomes = random(seed).sample(LO01..LO07, 4)
for each outcome pick one item whose Bloom level fits the slot; never repeat an item for the same student
```
