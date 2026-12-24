from ingest.run import word_chunks


def test_word_chunks_preserve_source_page_and_cap_size():
    passages = word_chunks("word " * 901, "lecture.pdf", 7, "Agents")
    assert [len(p.text.split()) for p in passages] == [451, 450]
    assert all(p.source == "lecture.pdf" and p.page == 7 and p.heading == "Agents" for p in passages)


def test_empty_text_has_no_passages():
    assert word_chunks(" \n ", "lecture.pdf", 1) == []
