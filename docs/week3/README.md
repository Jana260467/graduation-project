# Week 3 Student 1 working files

Status: **draft preparation only**. The blueprint grid is derived from the checked-in AI201 syllabus and course package. Subject experts must set the target counts and approve or change the cells during the Week 3 workshop.

| Work item | Current preparation | Gate before acceptance |
|---|---|---|
| Blueprint grid | [`blueprint-grid.csv`](blueprint-grid.csv): 27 current LO/Bloom cells, source trace, blank target counts | SMEs confirm the official outcomes, cells, levels, counts, and rubric links |
| Search pipeline | [`../../ingest/README.md`](../../ingest/README.md) and [`../../ingest/run.py`](../../ingest/run.py) provide Docling conversion, page-traceable chunks, BGE-M3 embeddings, pgvector rebuild and top-five query commands. | Receive approved course files; install dependencies and start PostgreSQL; run the index and record reproducible evidence |
| Search acceptance | [`../../eval/results/week3-search.csv`](../../eval/results/week3-search.csv) is ready with 20 blank SME rows; [`sme-workshop-template.md`](sme-workshop-template.md) lists the evidence to collect | SMEs provide 20 question/expected-passage pairs; record top-five hit/miss and require at least 16 hits |
| Chat stub | [`../../models/stubs/chat/README.md`](../../models/stubs/chat/README.md) reuses the existing mock OpenAI-compatible server | Confirm the v1 chat request/response shape with both leads; add recognition, voice and turn-decision fixtures with their owners |
| Model endpoints | Existing contract #3 v0 and endpoint writer remain the source of the current shape | Tech lead freezes v1; IT confirms real address, authentication, timeouts and limits; do not treat the example IP as verified |

The Week 3 Wednesday demo calls for the search system to run on the Sparks. Local development and repeatable tests can start before that, but local or mock results do not count as the Spark demo or the 20-question acceptance result.
