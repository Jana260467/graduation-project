# Question items: schema v0 and generation prompt v0 (Week 2 · Student 1)

| File | What |
|---|---|
| [item_schema.v0.json](item_schema.v0.json) | Item schema v0: the guide's fields (ID, course, blueprint cell + topic, level, question, expected points, follow-ups, rubric criteria, source page, status, author, version). Superset of contract #4 |
| [item_schema.py](item_schema.py) | Validation (schema + content rules: weights sum to 1, follow-ups target real points, quote is verbatim in the cited section, cell exists in the syllabus) and conversion to contract #4 |
| [examples/](examples/) | 2 example items (bank items 0005 and 0018 extended with follow-ups and rubric criteria) |
| [course.py](course.py) | Parses course/AI201: outcomes, units, sections, blueprint cells |
| [generation_prompt_v0.json](generation_prompt_v0.json) · [generation-prompt-v0.md](generation-prompt-v0.md) | Generation prompt v0 (exact text) and why it is written that way |
| [generate.py](generate.py) | Runs the prompt for one cell, checks every item, assigns IDs, saves drafts + a trial report |
| [review_sheet.py](review_sheet.py) | Expert review: `make` a sheet of draft items, `apply` the experts' approve / revise / reject (approval needs `bloom_ok = yes` and an expert reviewer) |
| [trial/](trial/) | Trial output on 2 blueprint cells (AI201-LO03-B4, AI201-LO05-B5): prompt, raw response, accepted items, report |

```bash
python models/qgen/item_schema.py                       # validate the examples (or pass files)
python models/qgen/generate.py --cell AI201-LO03-B4 --print-prompt
python models/qgen/generate.py --cell AI201-LO03-B4 --n 3 --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-32B
python -m pytest models/qgen/tests
```

Rules the code enforces: the model never sets the ID, status, author or version; every item is `draft`; an
item is rejected if its quote is not word for word in the cited section of the cell's own lecture unit, if
its weights do not sum to 1, if it has keys outside the schema, or if it does not also convert to a valid
contract #4 item. `approved` is only possible with an SME `review` block.
