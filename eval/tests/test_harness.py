import json
import shutil
from pathlib import Path

import pytest

from harness.loader import ExportError, load_exports
from harness.metrics import grade_agreement, latency_summary, question_stacking_rate, wer
from harness.results import validate_results
from harness.run import evaluate, main
from harness.text_norm import normalize_arabic

SAMPLES = Path(__file__).resolve().parents[1] / "sample_exports"


def test_normalize_arabic():
    assert normalize_arabic("أَكْبَرُ  مِنْ ـــ إجابة!") == "اكبر من اجابه"
    assert normalize_arabic("O(1) ٣") == "o 1 3"


def test_wer_basic():
    assert wer(["a b c d"], ["a b c d"]) == 0
    assert wer(["a b c d"], ["a x c"]) == 0.5


def test_question_stacking():
    assert question_stacking_rate(["ليه؟", "إيه ده؟ وليه؟", "ok"]) == pytest.approx(1 / 3)


def test_grade_agreement_and_latency():
    assert grade_agreement([0.5, 1.0], [0.75, 1.0])["mae"] == 0.125
    assert latency_summary([100, 200, 300])["median_ms"] == 200


def test_reads_one_export_per_file_and_evaluates():
    exports = load_exports(SAMPLES)
    res = evaluate(exports)
    validate_results(res)
    m = {x["name"]: x["value"] for x in res["metrics"]}
    assert m["sessions"] == len(list(SAMPLES.glob("*.json")))
    assert 0 < m["wer"] < 0.2
    assert m["question_stacking_rate"] == 0


def test_invalid_export_rejected(tmp_path):
    bad = json.loads(next(SAMPLES.glob("*.json")).read_text(encoding="utf-8"))
    bad["contract"] = "something_else"
    (tmp_path / "bad.json").write_text(json.dumps(bad), encoding="utf-8")
    with pytest.raises(ExportError):
        load_exports(tmp_path)


def test_cli_writes_results(tmp_path):
    for f in SAMPLES.glob("*.json"):
        shutil.copy(f, tmp_path)
    out = tmp_path / "res.json"
    assert main(["--input", str(tmp_path), "--output", str(out)]) == 0
    assert json.loads(out.read_text(encoding="utf-8"))["component"] == "eval_harness"
