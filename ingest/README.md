# Week 3 course search index

This utility converts approved PDF, PPT and PPTX course files through Docling, keeps each passage's source filename and page, embeds passages with BGE-M3, and stores them in PostgreSQL with pgvector. It accepts Arabic and English text through the same multilingual model. The source materials must be approved originals; the checked-in synthetic Markdown pack is not used as an official-source substitute.

## Setup and rebuild

Start PostgreSQL with the `vector` extension available, then install the optional ingestion dependencies:

```powershell
python -m pip install -r ingest/requirements.txt
$env:DATABASE_URL = "postgresql://USER:PASSWORD@HOST:5432/DB"
python ingest/run.py PATH_TO_APPROVED_COURSE_FILES
```

Each rebuild converts all PDF/PPT/PPTX files under the directory and atomically replaces `course_passages`. The first run downloads BAAI/bge-m3 unless it is already cached. The table uses BGE-M3's 1024-dimension dense vectors. For a query:

```powershell
python ingest/run.py PATH_TO_APPROVED_COURSE_FILES --query "اكتب سؤال البحث هنا" --top-k 5
```

The output includes source, page, heading and passage so an answer can cite its evidence. This is retrieval plumbing only: it does not claim SME relevance or a Week 3 acceptance score. Record the 20 SME questions, expected source/page, observed top five and hit/miss in `eval/results/week3-search.csv`; the plan requires at least 16/20 hits.

## Current run status

**No course index and no 20-question search result is claimed yet.** What was rehearsed on 24 Dec 2026:

| Step | Result |
|---|---|
| Extraction (Docling 2.159) | Real run on 7 PPTX files made from the AI201 lecture notes: 50 passages, each with its file, slide number and heading |
| Storage and top-five query (PostgreSQL 16, pgvector 0.6) | Real run: index built and queried |
| Embeddings (BGE-M3) | **Not run.** The model could not be downloaded there. A simple word-matching stand-in filled the vectors, so the rehearsal says nothing about search quality |
| PDF files | **Not run.** Docling downloads its layout models on the first PDF |
| Official course files, 20 SME questions | Not received |

Old `.ppt` files need LibreOffice on the machine; otherwise save them as `.pptx` first. Slides are short, so most passages are below 300 words: a passage never crosses a slide, which keeps the page reference exact. Keep the originals in an approved access-controlled location; do not commit restricted course material or database credentials.

Docling uses `DocumentConverter` and document item provenance; BGE-M3 uses its dense multilingual encoder; pgvector stores and ranks vectors with cosine distance. See [Docling](https://docling.org/doc/), [FlagEmbedding BGE-M3 examples](https://github.com/FlagOpen/FlagEmbedding/blob/master/examples/inference/embedder/encoder_only/m3_single_device.py), and [pgvector-python](https://github.com/pgvector/pgvector-python).
