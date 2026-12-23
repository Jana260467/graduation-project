# Week 3 Student 1 working files

Status: **draft preparation only**. The blueprint grid is derived from the checked-in AI201 syllabus and course package. Subject experts must set the target counts and approve or change the cells during the Week 3 workshop.

| Work item | Current preparation | Gate before acceptance |
|---|---|---|
| Blueprint grid | [`blueprint-grid.csv`](blueprint-grid.csv): 27 current LO/Bloom cells, source trace, blank target counts | SMEs confirm the official outcomes, cells, levels, counts, and rubric links |
| Search pipeline | No official PDFs/slides are in the repository. The checked-in Markdown course pack is not a substitute for the official materials named in the plan. | Receive approved course files; then implement Docling conversion, page-aware chunks, BGE-M3 embeddings and PostgreSQL vector index |
| Search acceptance | No SME questions or expected passages have been supplied | SMEs provide 20 question/expected-passage pairs; record top-five hit/miss and require at least 16 hits |
| Chat stub | [`../../models/stubs/chat/README.md`](../../models/stubs/chat/README.md) reuses the existing mock OpenAI-compatible server | Confirm the v1 chat request/response shape with both leads; add recognition, voice and turn-decision fixtures with their owners |
| Model endpoints | Existing contract #3 v0 and endpoint writer remain the source of the current shape | Tech lead freezes v1; IT confirms real address, authentication, timeouts and limits; do not treat the example IP as verified |

The Week 3 Wednesday demo calls for the search system to run on the Sparks. Local development and repeatable tests can start before that, but local or mock results do not count as the Spark demo or the 20-question acceptance result.
