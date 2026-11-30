import csv
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "arabic_check"))
import run_check  # noqa: E402
import score_ratings  # noqa: E402
from mock_vllm import MODEL_ID, REPLY, start_in_thread  # noqa: E402


def test_prompts_file():
    prompts = run_check.load_prompts(run_check.HERE / "prompts.jsonl")
    assert len(prompts) == 10
    assert {p["variety"] for p in prompts} == {"msa", "ar-EG"}


def test_full_check_flow(tmp_path):
    srv, url = start_in_thread()
    try:
        models = tmp_path / "models.json"
        models.write_text(json.dumps({"models": [{"label": "mock", "base_url": f"{url}/v1", "model_id": MODEL_ID}]}))
        sheet = tmp_path / "sheet.csv"
        assert run_check.main(["--models", str(models), "--out", str(sheet)]) == 0
    finally:
        srv.shutdown()
    with sheet.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 10 and rows[0]["answer"] == REPLY
    # the expert fills in ratings
    for r in rows:
        r.update(fluency_1_5="5", correctness_1_5="4", dialect_fit_1_5="4", instruction_following_1_5="3")
    res = score_ratings.score(rows, "Expert A")
    m = {x["name"]: x["value"] for x in res["metrics"]}
    assert m[f"{MODEL_ID}:overall_1_5"] == 4.0
    assert m["missing_ratings"] == 0


def test_out_of_range_rating_rejected():
    row = {"model_label": "m", "model_id": "m", "prompt_id": "A01", "variety": "msa", "task": "t", "fluency_1_5": "7"}
    with pytest.raises(ValueError):
        score_ratings.score([row], "Expert A")
