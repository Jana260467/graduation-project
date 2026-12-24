import json
from pathlib import Path

import requests

from ingest.run import Passage, item_text, passage_id, word_chunks
from mock_vllm import start_in_thread

ROOT = Path(__file__).resolve().parents[1]


def test_word_chunks_preserve_source_page_and_cap_size():
    passages = word_chunks("word " * 901, "lecture.pdf", 7, "Agents")
    assert [len(p.text.split()) for p in passages] == [451, 450]
    assert all(p.source == "lecture.pdf" and p.page == 7 and p.heading == "Agents" for p in passages)


def test_empty_text_has_no_passages():
    assert word_chunks(" \n ", "lecture.pdf", 1) == []


def test_repeated_text_gets_its_own_id():
    # The same words on the same page under two headings used to break the rebuild (duplicate primary key).
    a, b = Passage("lecture.pdf", 1, "Agents", "same text"), Passage("lecture.pdf", 1, "Summary", "same text")
    ids = [passage_id(p, i) for i, p in enumerate([a, b, a])]
    assert len(set(ids)) == 3


def test_table_text_is_kept():
    class Table:  # shaped like a Docling TableItem: no .text, exports Markdown
        data = object()

        def export_to_markdown(self, document):
            return "| Algorithm | Complete |\n|---|---|\n| BFS | Yes |"

    assert "BFS" in item_text(Table(), document=None)


def test_chat_stub_fixture_matches_the_mock_server():
    fixtures = ROOT / "models" / "stubs" / "chat"
    server, base = start_in_thread()
    try:
        request = json.loads((fixtures / "request.json").read_text(encoding="utf-8"))
        answer = requests.post(f"{base}/v1/chat/completions", json=request, timeout=10).json()
    finally:
        server.shutdown()
    assert answer == json.loads((fixtures / "response.json").read_text(encoding="utf-8"))
