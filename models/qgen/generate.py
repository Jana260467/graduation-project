"""Question generation with prompt v0 (Week 2, Student 1).

Input: ONE blueprint cell (outcome x Bloom level) and its source pages (the lecture unit of that outcome).
Output: items in item schema v0, nothing else. Every item cites a passage that must appear word for word in
the cited section; items are always `draft` (only experts approve). The code, not the model, sets the ID,
the cell, the status, the author and the version.

    # show the exact prompt for a cell
    python models/qgen/generate.py --cell AI201-LO03-B4 --print-prompt
    # generate with a model served by vLLM (on Spark 1)
    python models/qgen/generate.py --cell AI201-LO03-B4 --n 3 --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-32B
    # process a response that was produced elsewhere with the same prompt (records which model wrote it)
    python models/qgen/generate.py --cell AI201-LO03-B4 --response-file raw.txt --author-model <model id>

Accepted items go to models/qgen/trial/<cell>/<item_id>.json; the raw response and a trial report (harness
results format, component question_generation) go next to them, rejected items with their reasons.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (HERE, ROOT / "eval"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import course  # noqa: E402
from harness.results import add_metric, new_results, write_results  # noqa: E402
from item_schema import contract4_errors, item_errors  # noqa: E402

PROMPT_PATH = HERE / "generation_prompt_v0.json"
TRIAL_DIR = HERE / "trial"
MODEL_KEYS = {"question", "expected_points", "follow_ups", "rubric_criteria", "source"}


class GenerationError(RuntimeError):
    pass


def load_prompt() -> dict:
    return json.loads(PROMPT_PATH.read_text(encoding="utf-8"))


def _example_for(cell: dict) -> tuple[str, str]:
    """A bank item at the closest Bloom level from ANOTHER outcome (style example, paper finding:
    examples + level definitions improve level match)."""
    bank = [b for b in course.load_bank() if b["outcome"]["outcome_id"] != cell["outcome_id"]]
    if not bank:
        return "(none)", "§1.1 What is AI?"
    best = min(bank, key=lambda b: (abs(b["bloom_level"]["level"] - cell["bloom_level"]), b["item_id"]))
    ex = {"question": best["question"], "expected_points": best["expected_answer_points"],
          "source": {"location": best["source_passage"]["location"], "quote": best["source_passage"]["text"]}}
    return (f"(Bloom {best['bloom_level']['level']} {best['bloom_level']['name']}) "
            + json.dumps(ex, ensure_ascii=False)), best["source_passage"]["location"]


def build_messages(cell_id: str, n: int = 3, variety: str = "ar-EG") -> list[dict]:
    if not 1 <= n <= 5:
        raise GenerationError("n must be 1..5 items per call")
    pv = load_prompt()
    if variety not in pv["variety_rules"]:
        raise GenerationError(f"variety must be one of {sorted(pv['variety_rules'])}")
    cell = course.get_cell(cell_id)
    rubric = json.loads(course.RUBRIC.read_text(encoding="utf-8"))
    criteria = ", ".join(f"{c['criterion_id']} {c['name']}" for c in rubric["criteria"])
    source_text = Path(ROOT / cell["source_document"]).read_text(encoding="utf-8").strip()
    example, ex_loc = _example_for(cell)
    system = pv["system"].format(course_id=course.course_id(), variety_rule=pv["variety_rules"][variety],
                                 rubric_id=rubric["rubric_id"], criteria=criteria, n=n)
    user = pv["user_template"].format(cell_id=cell["cell_id"], outcome_id=cell["outcome_id"],
                                      outcome_text=cell["outcome_text"], topic=cell["topic"],
                                      bloom_level=cell["bloom_level"], bloom_name=cell["bloom_name"],
                                      bloom_rule=pv["bloom_guide"][str(cell["bloom_level"])], example=example,
                                      source_document=cell["source_document"], source_text=source_text, n=n,
                                      example_location=ex_loc)
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def call_model(base_url: str, model: str, messages: list[dict], temperature: float = 0.4, max_tokens: int = 3000,
               extra_body: dict | None = None, api_key: str | None = None, timeout: float = 300) -> str:
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    body = {"model": model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens,
            **(extra_body or {})}
    try:
        r = requests.post(f"{base_url.rstrip('/')}/chat/completions", json=body, headers=headers, timeout=timeout)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"] or ""
    except (requests.RequestException, KeyError, IndexError, ValueError) as e:
        raise GenerationError(f"model call failed: {e}") from e


def parse_response(text: str) -> tuple[list, list[str]]:
    """Raw model text -> list of raw item dicts. Notes record any leniency (fences, think blocks)."""
    notes = []
    t = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()
    m = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", t, flags=re.S)
    if m:
        t, _ = m.group(1), notes.append("response was wrapped in a code fence (prompt says no fences)")
    try:
        obj = json.loads(t)
    except json.JSONDecodeError as e:
        raise GenerationError(f"response is not JSON: {e.msg} at char {e.pos}") from e
    items = obj.get("items") if isinstance(obj, dict) else obj
    if not isinstance(items, list):
        raise GenerationError('response must be {"items": [...]}')
    return items, notes


def next_number(extra_dirs: list[Path] | None = None) -> int:
    """Next free 4-digit sequence number across the bank and everything under models/qgen/ (examples, all
    trial folders), plus any extra output folder."""
    nums = [0]
    for d in [course.BANK, HERE] + (extra_dirs or []):
        for f in Path(d).rglob("*.json"):
            m = re.search(r"-B[1-6]-(\d{4})", f.name)
            if m:
                nums.append(int(m.group(1)))
    return max(nums) + 1


def finalise(raw: dict, cell: dict, number: int, author_model: str, prompt_version: str, now: str) -> tuple[dict | None, list[str]]:
    """Add the system-owned fields to one raw item and check it. Returns (item, []) or (None, reasons)."""
    if not isinstance(raw, dict):
        return None, ["item is not a JSON object"]
    reasons = []
    unknown = set(raw) - MODEL_KEYS
    if unknown & {"status", "review", "item_id", "author"}:
        reasons.append("model tried to set status / review / ID / author (the system sets them; only experts approve)")
    if unknown:
        reasons.append(f"unexpected keys {sorted(unknown)}")
    if reasons:
        return None, reasons
    src = dict(raw.get("source") or {})
    src.setdefault("page", None)
    item = {"schema": "qgen_item", "schema_version": "0.1.0",
            "item_id": f"{cell['cell_id']}-{number:04d}", "course_id": course.course_id(),
            "blueprint_cell": {k: cell[k] for k in ("cell_id", "outcome_id", "outcome_text", "bloom_level", "bloom_name", "topic")},
            **{k: raw.get(k) for k in ("question", "expected_points", "follow_ups", "rubric_criteria")},
            "source": src, "status": "draft",
            "author": {"kind": "model", "id": author_model, "prompt_version": prompt_version},
            "item_version": "0.1.0", "created_at": now}
    if src.get("document") != cell["source_document"]:
        reasons.append(f"cites {src.get('document')}, but the cell's source pages are {cell['source_document']}")
    reasons += item_errors(item)
    if not reasons:
        reasons += [f"contract #4: {e}" for e in contract4_errors(item)]
    return (None, reasons) if reasons else (item, [])


def run(cell_id: str, response_text: str, author_model: str, out_dir: Path | None = None, n: int | None = None,
        variety: str = "ar-EG", run_info: dict | None = None) -> dict:
    cell = course.get_cell(cell_id)
    pv = load_prompt()
    out_dir = Path(out_dir or TRIAL_DIR / cell_id)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "raw-response.txt").write_text(response_text, encoding="utf-8")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    res = new_results("question_generation",
                      subject={"cell_id": cell_id, "author_model": author_model, "prompt_version": pv["prompt_version"],
                               "variety": variety, "requested_items": n},
                      environment=run_info or {})
    try:
        raws, notes = parse_response(response_text)
    except GenerationError as e:
        res["notes"] = f"response rejected: {e}"
        add_metric(res, "items_accepted", 0)
        write_results(res, out_dir / "trial-report.json")
        return res
    number = next_number([out_dir])
    accepted = 0
    for i, raw in enumerate(raws, 1):
        item, reasons = finalise(raw, cell, number, author_model, pv["prompt_version"], now)
        if item:
            (out_dir / f"{item['item_id']}.json").write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n",
                                                            encoding="utf-8")
            res["items"].append({"index": i, "accepted": True, "item_id": item["item_id"],
                                 "source": f"{item['source']['location']}"})
            accepted += 1
            number += 1
        else:
            res["items"].append({"index": i, "accepted": False, "reasons": reasons})
    add_metric(res, "items_returned", len(raws))
    add_metric(res, "items_accepted", accepted)
    add_metric(res, "items_rejected", len(raws) - accepted)
    add_metric(res, "items_approved", 0, note="always 0: only experts approve")
    if n is not None and len(raws) != n:
        notes.append(f"asked for {n} items, got {len(raws)}")
    res["notes"] = "; ".join(notes) or "ok"
    write_results(res, out_dir / "trial-report.json")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cell", required=True, help="blueprint cell, e.g. AI201-LO03-B4")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--variety", default="ar-EG", choices=["ar-EG", "msa"])
    ap.add_argument("--print-prompt", action="store_true")
    ap.add_argument("--base-url")
    ap.add_argument("--model")
    ap.add_argument("--response-file", type=Path, help="raw response produced elsewhere with this exact prompt")
    ap.add_argument("--author-model", help="model that wrote --response-file")
    ap.add_argument("--temperature", type=float, default=0.4)
    ap.add_argument("--extra-body", default="{}")
    ap.add_argument("--out-dir", type=Path)
    a = ap.parse_args(argv)
    try:
        messages = build_messages(a.cell, a.n, a.variety)
        if a.print_prompt:
            for m in messages:
                print(f"===== {m['role']} =====\n{m['content']}\n")
            return 0
        if a.response_file:
            if not a.author_model:
                raise GenerationError("--author-model is required with --response-file (who wrote it?)")
            text, author, info = a.response_file.read_text(encoding="utf-8"), a.author_model, {"mode": "response-file"}
        elif a.base_url and a.model:
            text = call_model(a.base_url, a.model, messages, a.temperature, extra_body=json.loads(a.extra_body),
                              api_key=os.environ.get("VLLM_API_KEY"))
            author, info = a.model, {"mode": "live", "base_url": a.base_url, "temperature": a.temperature}
        else:
            raise GenerationError("give --base-url and --model, or --response-file and --author-model")
        res = run(a.cell, text, author, a.out_dir, a.n, a.variety, info)
    except (GenerationError, KeyError, OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for it in res["items"]:
        print(("accepted " + it["item_id"]) if it["accepted"] else f"rejected #{it['index']}: {'; '.join(it['reasons'])}")
    print(f"\n{res['notes']}  ->  {(a.out_dir or TRIAL_DIR / a.cell)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
