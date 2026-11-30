# Arabic quality check (Student 1 with an Arabic expert, Tue 5 Jan afternoon — exit item 9)

1. `cp eval/arabic_check/models.example.json eval/arabic_check/models.json` and put in Spark 1's address and model IDs (contract #3).
2. `python eval/arabic_check/run_check.py` → `ratings_sheet.csv` (10 prompts × each model). Opens in Excel with Arabic shown correctly.
3. The expert fills `fluency_1_5`, `correctness_1_5`, `dialect_fit_1_5`, `instruction_following_1_5` and a comment for every row.
4. `python eval/arabic_check/score_ratings.py --sheet eval/arabic_check/ratings_sheet.csv --expert "Expert A" --out eval/results/arabic-check.json`
5. Write the short note: copy [NOTE-template.md](NOTE-template.md) to `docs/arabic-check-note.md` and fill it from the results.

Prompts ([prompts.jsonl](prompts.jsonl)): MSA and Egyptian Arabic; question generation, follow-up, explanation,
understanding, grading with evidence, calm tone, instruction following, code-switching — all on AI201 topics.
