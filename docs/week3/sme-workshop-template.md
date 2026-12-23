# Week 3 SME workshop handoff

Use this sheet during the subject-expert workshop. Do not fill in decisions on behalf of SMEs. Keep source files in the approved project location; record only source names, page/section references, and reviewer-provided decisions here.

## Search acceptance set

Collect 20 questions in Arabic or English. For each question, the SME supplies the expected source, page, and the passage or evidence that should appear in the search results. Use [`eval/results/week3-search.csv`](../../eval/results/week3-search.csv). After indexing the approved files, record the actual top five source/page pairs and mark `hit_at_5` as `yes` only when an expected source/page is present. The plan's threshold is at least 16 hits out of 20.

```csv
question_id,question_ar_or_en,expected_source,expected_page,expected_passage_or_evidence,reviewer
SME-01,,,,,
```

## Blueprint workshop

Fill the blank target counts and decision/notes cells in [`blueprint-grid.csv`](blueprint-grid.csv). The SME should confirm or revise the LO, Bloom level, topic/source trace, target item count, and rubric expectation for each cell. Capture the reviewer name/role and workshop date in the notes.

## Open decisions to capture

| Decision | Owner | Result / source |
|---|---|---|
| Official course PDFs/slides approved for indexing and location | Course owner / DPO | Pending |
| Blueprint cells and item counts approved | Subject experts | Pending |
| 20 search questions and expected source/page supplied | Subject experts | Pending |
| v1 chat and endpoint contract shape agreed | Student 1 + both leads / tech lead | Pending |
| Real endpoint address, auth, timeout and limits verified | IT | Pending |

Once inputs arrive, run the index rebuild, record retrieval results, compute hit@5, and attach the report to the Week 3 review. A blank template is not an acceptance result.
