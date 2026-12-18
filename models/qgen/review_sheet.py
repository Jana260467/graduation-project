"""Expert (SME) review of draft question items (Week 2, Student 1).

Only an expert may move an item to expert_reviewed or approved. This script makes that easy and keeps it
honest: it writes a review sheet for the experts and applies the decisions they return. Students never fill
in the decision columns.

    # 1. sheet for the experts (CSV, opens in Excel with Arabic)
    python models/qgen/review_sheet.py make models/qgen/trial/*/AI201-*.json --out item-review-sheet.csv
    # 2. after the experts return it
    python models/qgen/review_sheet.py apply item-review-sheet-returned.csv --reviewer SME-1

Decisions: approve | revise | reject | (empty = not reviewed yet). `bloom_ok` (yes/no) records whether the item
really tests its intended Bloom level (the paper shows generators often miss it).
approve  -> status approved, review block added (reviewed_by_role sme)
revise   -> status expert_reviewed, comment kept, item must be edited and reviewed again before use
reject   -> status retired
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from item_schema import item_errors  # noqa: E402

DECISION_COLUMNS = ["decision_approve_revise_reject", "bloom_ok_yes_no", "expert_comment"]
COLUMNS = ["item_id", "file", "cell", "bloom_level", "question_ar", "question_en", "expected_points",
           "follow_ups", "source_location", "source_quote"] + DECISION_COLUMNS
STATUS_FOR = {"approve": "approved", "revise": "expert_reviewed", "reject": "retired"}


class ReviewError(RuntimeError):
    pass


def make_sheet(files: list[Path], out: Path) -> int:
    rows = []
    for f in files:
        it = json.loads(Path(f).read_text(encoding="utf-8"))
        if it.get("schema") != "qgen_item":
            raise ReviewError(f"{f} is not an item schema v0 file")
        rows.append({"item_id": it["item_id"], "file": Path(f).resolve().relative_to(ROOT).as_posix(),
                     "cell": it["blueprint_cell"]["cell_id"], "bloom_level": f"{it['blueprint_cell']['bloom_level']} {it['blueprint_cell']['bloom_name']}",
                     "question_ar": it["question"]["ar"], "question_en": it["question"].get("en", ""),
                     "expected_points": " | ".join(f"{p['point_id']} ({p['weight']}{', required' if p['required'] else ''}): {p['text']}" for p in it["expected_points"]),
                     "follow_ups": " | ".join(f"{x['follow_up_id']}: {x['ar']}" for x in it["follow_ups"]),
                     "source_location": it["source"]["location"], "source_quote": it["source"]["quote"]})
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({**r, **{c: "" for c in DECISION_COLUMNS}})
    return len(rows)


def apply_sheet(sheet: Path, reviewer: str, now: str | None = None) -> dict:
    if not reviewer or reviewer.lower().startswith("student"):
        raise ReviewError("--reviewer must name the expert (role or initials), never a student")
    now = now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    done = {"approved": [], "expert_reviewed": [], "retired": [], "not_reviewed": []}
    with Path(sheet).open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    problems = []
    for r in rows:
        d = (r.get("decision_approve_revise_reject") or "").strip().lower()
        if not d:
            done["not_reviewed"].append(r["item_id"])
            continue
        if d not in STATUS_FOR:
            problems.append(f"{r['item_id']}: decision '{d}' must be approve, revise or reject")
            continue
        bloom_ok = (r.get("bloom_ok_yes_no") or "").strip().lower()
        if d == "approve" and bloom_ok != "yes":
            problems.append(f"{r['item_id']}: cannot approve unless bloom_ok is yes")
            continue
        path = ROOT / r["file"]
        item = json.loads(path.read_text(encoding="utf-8"))
        if item["item_id"] != r["item_id"]:
            problems.append(f"{r['item_id']}: file {r['file']} holds {item['item_id']}")
            continue
        item["status"] = STATUS_FOR[d]
        comment = (r.get("expert_comment") or "").strip()
        item["review"] = {"reviewed_by_role": "sme", "reviewer": reviewer, "reviewed_at": now,
                          "comment": f"bloom_ok={bloom_ok or 'not given'}" + (f"; {comment}" if comment else "")}
        errs = item_errors(item)
        if errs:
            problems.append(f"{r['item_id']}: {'; '.join(errs)}")
            continue
        path.write_text(json.dumps(item, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        done[item["status"]].append(item["item_id"])
    if problems:
        raise ReviewError("; ".join(problems))
    return done


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("items", nargs="+", type=Path)
    m.add_argument("--out", type=Path, default=ROOT / "eval" / "results" / "item-review-sheet.csv")
    a_ = sub.add_parser("apply")
    a_.add_argument("sheet", type=Path)
    a_.add_argument("--reviewer", required=True, help="expert's role or initials, e.g. SME-1 (no full names in Git)")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "make":
            n = make_sheet(a.items, a.out)
            print(f"review sheet with {n} items: {a.out}  -> send to the experts")
        else:
            done = apply_sheet(a.sheet, a.reviewer)
            for k, v in done.items():
                print(f"{k:<16} {len(v):>3}  {', '.join(v)}")
    except (ReviewError, OSError, KeyError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
