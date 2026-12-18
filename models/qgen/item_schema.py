"""Item schema v0: validation, the checks JSON Schema cannot express, and conversion to contract #4.

    python models/qgen/item_schema.py models/qgen/examples/*.json     # validate item files
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (HERE, ROOT / "contracts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import course  # noqa: E402
from validate import errors_for as contract_errors  # noqa: E402

SCHEMA_PATH = HERE / "item_schema.v0.json"
_VALIDATOR = Draft202012Validator(json.loads(SCHEMA_PATH.read_text(encoding="utf-8")), format_checker=FormatChecker())


def schema_errors(item: dict) -> list[str]:
    return [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}" for e in _VALIDATOR.iter_errors(item)]


def content_errors(item: dict) -> list[str]:
    """Rules beyond the JSON Schema: consistent IDs, weights sum to 1, follow-ups target real points,
    the quote really is in the cited section, the cell exists in the syllabus."""
    errs = []
    cell = item.get("blueprint_cell", {})
    iid = item.get("item_id", "")
    if cell and iid and not iid.startswith(cell.get("cell_id", "") + "-"):
        errs.append(f"item_id {iid} does not belong to cell {cell.get('cell_id')}")
    if cell and cell.get("bloom_name") != course.BLOOM_NAMES.get(cell.get("bloom_level")):
        errs.append("bloom_name does not match bloom_level")
    points = item.get("expected_points", [])
    if points and abs(sum(p.get("weight", 0) for p in points) - 1) > 1e-6:
        errs.append(f"expected point weights sum to {sum(p.get('weight', 0) for p in points):.3f}, not 1")
    if points and not any(p.get("required") for p in points):
        errs.append("no expected point is marked required")
    ids = [p.get("point_id") for p in points]
    if len(ids) != len(set(ids)):
        errs.append("duplicate point_id")
    for f in item.get("follow_ups", []):
        missing = set(f.get("targets_points", [])) - set(ids)
        if missing:
            errs.append(f"follow-up {f.get('follow_up_id')} targets unknown points {sorted(missing)}")
    src = item.get("source", {})
    if src and not course.quote_in_section(src.get("document", ""), src.get("location", ""), src.get("quote", "")):
        errs.append(f"source quote not found verbatim in {src.get('document')} {src.get('location')}")
    if cell:
        try:
            known = course.get_cell(cell.get("cell_id", ""))
            if known["outcome_text"] != cell.get("outcome_text") or known["bloom_level"] != cell.get("bloom_level"):
                errs.append("blueprint_cell differs from the syllabus")
        except KeyError as e:
            errs.append(str(e).strip("'\""))
    return errs


def item_errors(item: dict) -> list[str]:
    errs = schema_errors(item)
    return errs if errs else content_errors(item)


def to_contract4(item: dict) -> dict:
    """Item schema v0 -> contract #4 question_item v0 (the fields contract #4 does not have yet are dropped;
    see docs/contracts/student1-review-notes-week2.md for the proposed contract change)."""
    cell = item["blueprint_cell"]
    out = {
        "contract": "question_item", "version": "0.1.0",
        "item_id": item["item_id"], "course_id": item["course_id"],
        "outcome": {"outcome_id": cell["outcome_id"], "text": cell["outcome_text"]},
        "bloom_level": {"level": cell["bloom_level"], "name": cell["bloom_name"]},
        "question": item["question"],
        "expected_answer_points": [dict(p) for p in item["expected_points"]],
        "source_passage": {"document": item["source"]["document"], "location": item["source"]["location"],
                           "text": item["source"]["quote"]},
        "item_version": item["item_version"], "status": item["status"],
        "author": f"{item['author']['kind']}:{item['author']['id']}",
    }
    if item.get("review"):
        out["reviewed_by"] = f"sme:{item['review']['reviewer']}"
    if item.get("created_at"):
        out["created_at"] = item["created_at"]
    return out


def contract4_errors(item: dict) -> list[str]:
    return contract_errors(to_contract4(item), "question_item")


def main(argv: list[str]) -> int:
    files = [Path(a) for a in argv] or sorted((HERE / "examples").glob("*.json"))
    bad = 0
    for f in files:
        item = json.loads(f.read_text(encoding="utf-8"))
        errs = item_errors(item) or [f"contract #4: {e}" for e in contract4_errors(item)]
        print(("FAIL " if errs else "ok   ") + str(f))
        for e in errs:
            print("     " + e)
        bad += bool(errs)
    print(f"\n{len(files) - bad}/{len(files)} valid")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
