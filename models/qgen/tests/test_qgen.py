"""Item schema v0 and generation prompt v0 (Week 2, Student 1)."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

import course
import generate
from item_schema import contract4_errors, item_errors, schema_errors, to_contract4

HERE = Path(__file__).resolve().parents[1]
EXAMPLES = sorted((HERE / "examples").glob("*.json"))
TRIAL = sorted((HERE / "trial").glob("*/AI201-*.json"))
GUIDE_FIELDS = {"item_id", "course_id", "blueprint_cell", "question", "expected_points", "follow_ups",
                "rubric_criteria", "source", "status", "author", "item_version"}


def _load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def test_schema_has_every_field_the_guide_asks_for():
    schema = _load(HERE / "item_schema.v0.json")
    assert GUIDE_FIELDS <= set(schema["required"])
    assert "topic" in schema["properties"]["blueprint_cell"]["required"]


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.name)
def test_two_examples_validate_and_convert_to_contract_4(path):
    assert len(EXAMPLES) == 2
    item = _load(path)
    assert item_errors(item) == []
    assert contract4_errors(item) == []


def test_trial_output_two_cells_valid_cited_and_none_approved():
    cells = {p.parent.name for p in TRIAL}
    assert len(cells) == 2 and len(TRIAL) >= 4
    for p in TRIAL:
        item = _load(p)
        assert item_errors(item) == [], p.name
        assert item["status"] == "draft"
        assert item["author"]["kind"] == "model" and item["author"]["prompt_version"] == "qgen-prompt-0.1"
        assert course.quote_in_section(item["source"]["document"], item["source"]["location"], item["source"]["quote"])
        assert item["blueprint_cell"]["cell_id"] == p.parent.name
    for cell in cells:
        report = _load(HERE / "trial" / cell / "trial-report.json")
        assert next(m["value"] for m in report["metrics"] if m["name"] == "items_approved") == 0


def test_only_an_sme_review_allows_approved():
    item = _load(EXAMPLES[0])
    approved = {**item, "status": "approved"}
    assert schema_errors(approved)  # no review -> invalid
    approved["review"] = {"reviewed_by_role": "sme", "reviewer": "SME-1", "reviewed_at": "2027-01-12T10:00:00Z"}
    assert schema_errors(approved) == []
    approved["review"]["reviewed_by_role"] = "student"
    assert schema_errors(approved)


def test_content_checks_catch_bad_items():
    item = _load(EXAMPLES[0])
    bad_quote = copy.deepcopy(item)
    bad_quote["source"]["quote"] = "BFS always uses less memory than DFS."
    assert any("not found verbatim" in e for e in item_errors(bad_quote))
    bad_weights = copy.deepcopy(item)
    bad_weights["expected_points"][0]["weight"] = 0.9
    assert any("sum to" in e for e in item_errors(bad_weights))
    bad_target = copy.deepcopy(item)
    bad_target["follow_ups"][0]["targets_points"] = ["P9"]
    assert any("unknown points" in e for e in item_errors(bad_target))


def test_contract4_conversion_keeps_core_fields():
    item = _load(EXAMPLES[1])
    c4 = to_contract4(item)
    assert c4["item_id"] == item["item_id"] and c4["source_passage"]["text"] == item["source"]["quote"]
    assert c4["bloom_level"]["level"] == item["blueprint_cell"]["bloom_level"]


def test_blueprint_cells_come_from_the_syllabus():
    cells = course.blueprint_cells()
    outcomes = course.load_outcomes()
    assert len(outcomes) == 7
    assert len(cells) == sum(o.highest_bloom for o in outcomes)
    with pytest.raises(KeyError):
        course.get_cell("AI201-LO01-B6")  # LO01 only goes up to Bloom 2 in syllabus.md


def test_prompt_contains_cell_sources_and_rules():
    msgs = generate.build_messages("AI201-LO03-B4", n=2)
    user = msgs[1]["content"]
    assert "AI201-LO03-B4" in user and "## 3.4 Designing heuristics (8-puzzle)" in user
    assert "exactly 2 items" in msgs[0]["content"] and "only experts can approve" in msgs[0]["content"]
    with pytest.raises(generate.GenerationError):
        generate.build_messages("AI201-LO03-B4", n=9)


def test_pipeline_rejects_bad_model_output(tmp_path):
    good = {k: v for k, v in _load(EXAMPLES[0]).items() if k in generate.MODEL_KEYS}
    approved = {**good, "status": "approved"}
    wrong_doc = copy.deepcopy(good)
    wrong_doc["source"]["document"] = "course/AI201/lectures/07-ai-ethics.md"
    text = json.dumps({"items": [good, approved, wrong_doc]}, ensure_ascii=False)
    res = generate.run("AI201-LO02-B3", text, "test/model", out_dir=tmp_path, n=3)
    accepted = [i for i in res["items"] if i["accepted"]]
    assert len(accepted) == 1 and (tmp_path / f"{accepted[0]['item_id']}.json").is_file()
    reasons = " ".join(r for i in res["items"] if not i["accepted"] for r in i["reasons"])
    assert "only experts approve" in reasons and "source pages" in reasons
    not_json = generate.run("AI201-LO02-B3", "Here are your questions: ...", "test/model", out_dir=tmp_path / "x")
    assert "not JSON" in not_json["notes"]


def test_pipeline_against_mock_server(tmp_path):
    """Live path: generate.call_model talks to an OpenAI-compatible server (the mock answers with prose,
    which the pipeline must reject without crashing)."""
    from mock_vllm import MODEL_ID, start_in_thread
    srv, url = start_in_thread()
    try:
        text = generate.call_model(f"{url}/v1", MODEL_ID, generate.build_messages("AI201-LO02-B3", 1))
    finally:
        srv.shutdown()
    res = generate.run("AI201-LO02-B3", text, MODEL_ID, out_dir=tmp_path, n=1)
    assert res["items"] == [] and "not JSON" in res["notes"]


def test_expert_review_sheet_round_trip(tmp_path, monkeypatch):
    """Review sheet: experts' decisions are applied; approval needs bloom_ok=yes and an expert reviewer."""
    import csv
    import shutil
    import review_sheet
    root = tmp_path / "repo"
    (root / "items").mkdir(parents=True)
    src = TRIAL[0]
    dst = root / "items" / src.name
    shutil.copy(src, dst)
    monkeypatch.setattr(review_sheet, "ROOT", root)
    sheet = tmp_path / "sheet.csv"
    assert review_sheet.make_sheet([dst], sheet) == 1
    rows = list(csv.DictReader(sheet.open(encoding="utf-8-sig")))
    assert rows[0]["decision_approve_revise_reject"] == ""

    def write(decision, bloom_ok):
        rows[0]["decision_approve_revise_reject"], rows[0]["bloom_ok_yes_no"] = decision, bloom_ok
        with sheet.open("w", newline="", encoding="utf-8-sig") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    with pytest.raises(review_sheet.ReviewError):
        review_sheet.apply_sheet(sheet, "student 1")
    write("approve", "no")
    with pytest.raises(review_sheet.ReviewError):
        review_sheet.apply_sheet(sheet, "SME-1")
    write("approve", "yes")
    assert review_sheet.apply_sheet(sheet, "SME-1")["approved"] == [_load(src)["item_id"]]
    item = _load(dst)
    assert item["status"] == "approved" and item["review"]["reviewed_by_role"] == "sme"
    assert item_errors(item) == []
