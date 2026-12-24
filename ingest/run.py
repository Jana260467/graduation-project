"""Build a page-traceable BGE-M3 index from approved PDF/PPTX course files."""
from __future__ import annotations

import argparse
import hashlib
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Passage:
    source: str
    page: int
    heading: str
    text: str


def word_chunks(text: str, source: str, page: int, heading: str = "", minimum: int = 300, maximum: int = 500) -> list[Passage]:
    """Pack whitespace-delimited words into bounded passages, preserving provenance."""
    words = text.split()
    if not words:
        return []
    # Balance chunks so a short tail is folded into its predecessor when possible.
    count = max(1, (len(words) + maximum - 1) // maximum)
    if len(words) >= minimum and len(words) // count < minimum and count > 1:
        count -= 1
    base, extra = divmod(len(words), count)
    result = []
    start = 0
    for index in range(count):
        end = start + base + (1 if index < extra else 0)
        body = " ".join(words[start:end]).strip()
        if body:
            result.append(Passage(source=source, page=page, heading=heading, text=body))
        start = end
    return result


def passage_id(passage: Passage, position: int) -> str:
    """Unique per passage: the same text may appear twice (repeated slides, same text under two headings)."""
    return hashlib.sha256(f"{position}:{passage.source}:{passage.page}:{passage.heading}:{passage.text}".encode()).hexdigest()


def item_text(item, document) -> str:
    """Text of one Docling item. Tables have no .text, so export them as Markdown instead of losing them."""
    text = str(getattr(item, "text", "") or "").strip()
    if not text and hasattr(item, "export_to_markdown") and hasattr(item, "data"):
        text = item.export_to_markdown(document).strip()
    return text


def extract(path: Path, source: str | None = None) -> list[Passage]:
    """Use Docling and retain page provenance on each extracted document item.

    source is the name stored with each passage (default: the file name).
    """
    try:
        from docling.document_converter import DocumentConverter
    except ImportError as exc:
        raise RuntimeError("Install Week 3 dependencies: pip install -r ingest/requirements.txt") from exc
    source = source or path.name
    result = DocumentConverter().convert(str(path))
    sections: list[Passage] = []
    current_heading = ""
    page_text: dict[int, list[tuple[str, str]]] = {}
    for item, _level in result.document.iterate_items():
        label = str(getattr(getattr(item, "label", None), "value", getattr(item, "label", ""))).lower()
        text = item_text(item, result.document)
        if not text:
            continue
        if "heading" in label or "title" in label:
            current_heading = text
        prov = getattr(item, "prov", None) or []
        page = int(getattr(prov[0], "page_no", 1)) if prov else 1
        page_text.setdefault(page, []).append((current_heading, text))
    for page, blocks in sorted(page_text.items()):
        by_heading: dict[str, list[str]] = {}
        for heading, block in blocks:
            by_heading.setdefault(heading, []).append(block)
        for heading, heading_blocks in by_heading.items():
            sections.extend(word_chunks("\n\n".join(heading_blocks), source, page, heading))
    if not sections:
        # Keep a useful error for unsupported/empty source files.
        raise ValueError(f"Docling extracted no text from {path}")
    return sections


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path, help="directory containing approved PDFs/PPTX files")
    parser.add_argument("--dsn", default=os.getenv("DATABASE_URL"), help="PostgreSQL DSN (or DATABASE_URL)")
    parser.add_argument("--model", default="BAAI/bge-m3")
    parser.add_argument("--query", help="search the existing index instead of rebuilding it")
    parser.add_argument("--top-k", type=int, default=5)
    args = parser.parse_args()
    if not args.dsn:
        parser.error("set DATABASE_URL or pass --dsn")
    if args.query:
        try:
            from FlagEmbedding import BGEM3FlagModel
            import psycopg
            from pgvector.psycopg import register_vector
        except ImportError as exc:
            raise RuntimeError("Install Week 3 dependencies: pip install -r ingest/requirements.txt") from exc
        encoder = BGEM3FlagModel(args.model, use_fp16=False)
        vector = encoder.encode_queries([args.query])["dense_vecs"][0]
        with psycopg.connect(args.dsn) as conn:
            register_vector(conn)
            rows = conn.execute("SELECT source,page,heading,content,embedding <=> %s AS distance FROM course_passages ORDER BY embedding <=> %s LIMIT %s", (vector, vector, args.top_k)).fetchall()
        for source, page, heading, content, distance in rows:
            print(f"[{source}, p. {page}] {heading} (distance={distance:.4f})\n{content}\n")
        return 0
    files = sorted([*args.source_dir.glob("**/*.pdf"), *args.source_dir.glob("**/*.pptx"), *args.source_dir.glob("**/*.ppt")], key=lambda p: p.as_posix().casefold())
    if not files:
        parser.error(f"no PDF/PPT/PPTX files found in {args.source_dir}")
    passages = [p for file in files for p in extract(file, file.relative_to(args.source_dir).as_posix())]
    try:
        from FlagEmbedding import BGEM3FlagModel
        import psycopg
        from pgvector.psycopg import register_vector
    except ImportError as exc:
        raise RuntimeError("Install Week 3 dependencies: pip install -r ingest/requirements.txt") from exc
    encoder = BGEM3FlagModel(args.model, use_fp16=False)
    vectors = encoder.encode([p.text for p in passages], batch_size=8, max_length=8192)["dense_vecs"]
    with psycopg.connect(args.dsn, autocommit=False) as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(conn)
        conn.execute("CREATE TABLE IF NOT EXISTS course_passages (id text PRIMARY KEY, source text NOT NULL, page integer NOT NULL, heading text NOT NULL, content text NOT NULL, embedding vector(1024) NOT NULL)")
        # Rebuild is deliberately atomic: old index remains available if conversion or embedding fails.
        conn.execute("TRUNCATE course_passages")
        for position, (passage, vector) in enumerate(zip(passages, vectors, strict=True)):
            key = passage_id(passage, position)
            conn.execute("INSERT INTO course_passages(id, source, page, heading, content, embedding) VALUES (%s,%s,%s,%s,%s,%s)", (key, passage.source, passage.page, passage.heading, passage.text, vector))
        conn.commit()
    print(f"Indexed {len(passages)} passages from {len(files)} source files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
