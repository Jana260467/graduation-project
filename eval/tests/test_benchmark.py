"""Week 2 benchmark (Student 1): prompts, turn-decision check, runner against a mock server, blind sheet,
scoring and report. Runs in CI without a GPU."""
from __future__ import annotations

import csv
import json
import threading
from collections import Counter
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

from benchmark import blind, report, score
from benchmark.prompts import build_messages, check_prompt, load_prompts, system_prompts
from benchmark.run import BenchmarkError, check_extra_body, run_benchmark
from benchmark.turn_check import check_turn
from harness.results import validate_results
from mock_vllm import Handler

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = load_prompts()

GOOD = "test/qwen-like-7b"
FENCE = "test/gemma-like-9b"
BAD = "test/jais-like-13b"


# ---------------------------------------------------------------- prompts (complete when: a test checks count and fields)
def test_thirty_prompts_with_valid_fields_and_sources():
    assert len(PROMPTS) == 30
    assert len({p["prompt_id"] for p in PROMPTS}) == 30
    problems = [e for p in PROMPTS for e in check_prompt(p)]
    assert problems == []


def test_prompts_cover_all_outcomes_both_varieties_and_turn_decisions():
    assert set(p["outcome_id"] for p in PROMPTS) == {f"LO0{i}" for i in range(1, 8)}
    varieties = Counter(p["variety"] for p in PROMPTS)
    assert varieties["msa"] >= 10 and varieties["ar-EG"] >= 10
    assert sum(p["expects_turn_decision"] for p in PROMPTS) >= 10


def test_same_system_prompt_for_every_prompt_and_contract_actions_listed():
    sp = system_prompts()
    schema = json.loads((ROOT / "contracts/turn_decision.v0.schema.json").read_text(encoding="utf-8"))
    for a in schema["properties"]["action"]["enum"]:
        assert f'"{a}"' in sp["turn_decision"]
    systems = {build_messages(p, sp)[0]["content"] for p in PROMPTS}
    assert systems == {sp["free_text"], sp["turn_decision"]}
    for p in PROMPTS:  # every rendered prompt carries its quoted source
        assert p["source"]["quote"] in build_messages(p, sp)[1]["content"]


def test_check_prompt_catches_invented_quote():
    bad = {**PROMPTS[0], "source": {**PROMPTS[0]["source"], "quote": "A* is always faster than BFS."}}
    assert any("quote not found" in e for e in check_prompt(bad))


# ---------------------------------------------------------------- turn-decision check
TD_PROMPT = next(p for p in PROMPTS if p["expects_turn_decision"])
VALID = {"action": "follow_up", "item_id": TD_PROMPT["item_id"], "bloom_level": TD_PROMPT["bloom_level"],
         "utterance": "طيب، إزاي نعرف إن الطالب فاهم؟", "language": "ar", "reason": "probe the claim"}


def test_turn_check_strict_lenient_invalid():
    ok = check_turn(json.dumps(VALID, ensure_ascii=False), TD_PROMPT, "m", "p")
    assert ok.strict_valid and ok.lenient_valid and ok.action == "follow_up"
    fenced = check_turn("```json\n" + json.dumps(VALID) + "\n```", TD_PROMPT, "m", "p")
    assert not fenced.strict_valid and fenced.lenient_valid
    prose = check_turn("سأسأل الطالب: لماذا؟", TD_PROMPT, "m", "p")
    assert not prose.strict_valid and not prose.lenient_valid
    wrong_action = check_turn(json.dumps({**VALID, "action": "ask"}), TD_PROMPT, "m", "p")
    assert not wrong_action.lenient_valid
    extra_key = check_turn(json.dumps({**VALID, "score": 3}), TD_PROMPT, "m", "p")
    assert not extra_key.strict_valid


def test_turn_check_ignores_leaked_think_block():
    r = check_turn("<think>hmm</think>\n" + json.dumps(VALID), TD_PROMPT, "m", "p")
    assert r.strict_valid


def test_guided_decoding_is_refused():
    for key in ("response_format", "structured_outputs", "guided_json"):
        with pytest.raises(BenchmarkError):
            check_extra_body({key: {}})
    assert check_extra_body({"chat_template_kwargs": {"enable_thinking": False}})


# ---------------------------------------------------------------- runner against a mock server
class ThreeModelHandler(Handler):
    """Mock vLLM serving three fake models with different behaviour on turn-decision prompts."""

    def do_GET(self):
        if self.path == "/v1/models":
            return self._json(200, {"object": "list", "data": [{"id": m} for m in (GOOD, FENCE, BAD)]})
        if self.path == "/version":
            return self._json(200, {"version": "0.0.0-mock"})
        return super().do_GET()

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        assert not (set(req) & {"response_format", "structured_outputs", "guided_json"})
        model = req["model"]
        wants_json = "JSON" in req["messages"][0]["content"]
        if wants_json and model in (GOOD, FENCE):
            text = json.dumps(VALID, ensure_ascii=False)
            text = text if model == GOOD else f"```json\n{text}\n```"
        else:
            text = "أنا نموذج Qwen. طيب، ليه شايف إن الإجابة دي صح؟" if model == GOOD else "طيب، ليه؟"
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        words = text.split(" ")
        for i, w in enumerate(words):
            chunk = {"model": model, "choices": [{"index": 0, "delta": {"content": (" " if i else "") + w},
                                                   "finish_reason": None}]}
            self.wfile.write(f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n".encode())
        self.wfile.write(f"data: {json.dumps({'choices': [], 'usage': {'prompt_tokens': 50, 'completion_tokens': len(words) + 2}})}\n\n".encode())
        self.wfile.write(b"data: [DONE]\n\n")


@pytest.fixture(scope="module")
def server():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), ThreeModelHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/v1"
    srv.shutdown()


@pytest.fixture(scope="module")
def results(server, tmp_path_factory):
    out = {}
    d = tmp_path_factory.mktemp("bench")
    for m in (GOOD, FENCE, BAD):
        res = run_benchmark(server, m, memory_method="meminfo", host_label="ci-mock", log=lambda *_: None)
        path = d / f"{m.split('/')[1]}.json"
        path.write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
        out[m] = (path, res)
    return out


def _m(res, name):
    return next(m["value"] for m in res["metrics"] if m["name"] == name)


def test_runner_measures_all_machine_columns(results):
    path, res = results[GOOD]
    validate_results(res)
    assert res["component"] == "interviewer_benchmark"
    assert len(res["items"]) == 30 and _m(res, "prompts_failed") == 0
    assert _m(res, "ttft_median") > 0 and _m(res, "tokens_per_s_mean") > 0
    assert _m(res, "turn_decision_valid_pct") == 100.0
    assert res["environment"]["vllm_version"] == "0.0.0-mock"
    assert res["environment"]["settings"]["guided_decoding"] is False


def test_runner_strict_vs_lenient_and_invalid(results):
    assert _m(results[FENCE][1], "turn_decision_valid_pct") == 0.0
    assert _m(results[FENCE][1], "turn_decision_valid_lenient_pct") == 100.0
    assert _m(results[BAD][1], "turn_decision_valid_lenient_pct") == 0.0


def test_runner_refuses_model_not_served(server):
    with pytest.raises(BenchmarkError):
        run_benchmark(server, "not/served", log=lambda *_: None)


def test_runner_refuses_server_down():
    with pytest.raises(BenchmarkError):
        run_benchmark("http://127.0.0.1:9/v1", GOOD, log=lambda *_: None)


# ---------------------------------------------------------------- blind sheet (verified by: the sheet has no model names)
def test_blind_sheet_has_no_model_names(results, tmp_path):
    files = [results[m][0] for m in (GOOD, FENCE, BAD)]
    sheet, key_path = tmp_path / "sheet.csv", tmp_path / "private" / "key.json"
    key = blind.make_sheet(files, sheet, key_path, seed=7)
    text = sheet.read_text(encoding="utf-8-sig").lower()
    for word in ("test/", "qwen", "gemma", "jais"):
        assert word not in text
    assert key["redactions"] >= 1  # "Qwen" inside an answer was removed
    rows = list(csv.DictReader(sheet.open(encoding="utf-8-sig")))
    assert len(rows) == 90 and {r["model_label"] for r in rows} == {"A", "B", "C"}
    assert all(r["arabic_1_5"] == "" for r in rows)
    order = [r["prompt_id"] for r in rows]
    assert order != sorted(order)  # shuffled
    assert {v["model_id"] for v in key["labels"].values()} == {GOOD, FENCE, BAD}


def test_blind_key_folder_is_git_ignored():
    rules = (ROOT / "eval/benchmark/private/.gitignore").read_text(encoding="utf-8").split()
    assert "*" in rules


# ---------------------------------------------------------------- scoring and report
def _fill(sheet: Path, out: Path, value_for):
    rows = list(csv.DictReader(sheet.open(encoding="utf-8-sig")))
    for r in rows:
        r["arabic_1_5"] = value_for(r)
    with out.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return out


def test_score_unblinds_and_flags_weak_arabic(results, tmp_path):
    files = [results[m][0] for m in (GOOD, FENCE, BAD)]
    key = blind.make_sheet(files, tmp_path / "s.csv", tmp_path / "k.json", seed=1)
    label_good = next(k for k, v in key["labels"].items() if v["model_id"] == GOOD)
    filled = _fill(tmp_path / "s.csv", tmp_path / "f.csv", lambda r: "4" if r["model_label"] == label_good else "2")
    out = score.score(score.read_sheet(filled), key)
    assert out["models"][GOOD]["arabic_mean"] == 4.0 and out["models"][BAD]["arabic_mean"] == 2.0
    assert out["weak_arabic"] is False
    low = _fill(tmp_path / "s.csv", tmp_path / "low.csv", lambda r: "2")
    assert score.score(score.read_sheet(low), key)["weak_arabic"] is True
    bad = _fill(tmp_path / "s.csv", tmp_path / "bad.csv", lambda r: "7")
    with pytest.raises(score.ScoreError):
        score.score(score.read_sheet(bad), key)
    empty = _fill(tmp_path / "s.csv", tmp_path / "e.csv", lambda r: "")
    with pytest.raises(score.ScoreError):
        score.score(score.read_sheet(empty), key)


def test_report_fills_table_with_links_and_marks_non_spark(results, tmp_path):
    doc = tmp_path / "bench.md"
    doc.write_text(f"# x\n{report.START}\nold\n{report.END}\nend\n", encoding="utf-8")
    table = report.build_table([results[m] for m in (GOOD, FENCE, BAD)], None, doc.parent)
    report.update_doc(doc, table)
    text = doc.read_text(encoding="utf-8")
    assert "old" not in text and text.endswith("end\n")
    assert text.count("| ") >= 5 and "not measured" in text  # Arabic column empty until experts score
    assert "not Spark 1" in text
    assert "](" in text  # numbers link to their results files


def test_real_report_document_has_markers():
    text = (ROOT / "docs/benchmark-week2.md").read_text(encoding="utf-8")
    assert report.START in text and report.END in text
