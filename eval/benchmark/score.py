"""Un-blind the experts' Arabic scores (Week 2, Student 1). Run only after the sheet is returned.

    python eval/benchmark/score.py --sheet returned-sheet.csv --key eval/benchmark/private/blind-key-week2.json \
        --out eval/results/benchmark-arabic-scores.json

Checks every score is a whole number 1-5 and every row is scored, joins the labels back to the models with
the key, and reports the mean Arabic score per model (overall, MSA, Egyptian). The guide's rule: if no model
reaches 3, add a fourth candidate and tell the sponsor now. Students never fill in scores.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT / "eval") not in sys.path:
    sys.path.insert(0, str(ROOT / "eval"))
from harness.results import add_metric, new_results, write_results  # noqa: E402

PASS_SCORE = 3.0


class ScoreError(RuntimeError):
    pass


def read_sheet(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def score(sheet_rows: list[dict], key: dict, allow_missing: bool = False) -> dict:
    problems, missing = [], []
    by_model = defaultdict(lambda: defaultdict(list))
    for r in sheet_rows:
        rid = r.get("row_id", "")
        label = key["rows"].get(rid)
        if label is None:
            problems.append(f"{rid}: row is not in the key (was the sheet edited?)")
            continue
        if r.get("model_label") != label:
            problems.append(f"{rid}: label {r.get('model_label')} does not match the key")
            continue
        raw = (r.get("arabic_1_5") or "").strip()
        if not raw:
            missing.append(rid)
            continue
        try:
            val = float(raw)
        except ValueError:
            problems.append(f"{rid}: score '{raw}' is not a number")
            continue
        if val != int(val) or not 1 <= val <= 5:
            problems.append(f"{rid}: score {raw} must be a whole number from 1 to 5")
            continue
        model = key["labels"][label]["model_id"]
        by_model[model]["all"].append(val)
        by_model[model][r.get("variety", "?")].append(val)
    if len(sheet_rows) != len(key["rows"]):
        problems.append(f"sheet has {len(sheet_rows)} rows, key has {len(key['rows'])}")
    if problems:
        raise ScoreError("; ".join(problems[:20]))
    if missing and not allow_missing:
        raise ScoreError(f"{len(missing)} rows have no score (first: {', '.join(missing[:5])}); "
                         "send them back to the experts or use --allow-missing")
    summary = {}
    for label, info in sorted(key["labels"].items()):
        s = by_model.get(info["model_id"], {})
        summary[info["model_id"]] = {"blind_label": label, "n": len(s.get("all", [])),
                                     "arabic_mean": round(mean(s["all"]), 2) if s.get("all") else None,
                                     "arabic_mean_msa": round(mean(s["msa"]), 2) if s.get("msa") else None,
                                     "arabic_mean_ar_eg": round(mean(s["ar-EG"]), 2) if s.get("ar-EG") else None}
    best = max((v["arabic_mean"] for v in summary.values() if v["arabic_mean"] is not None), default=None)
    return {"models": summary, "missing_rows": missing, "best_mean": best,
            "weak_arabic": best is None or best < PASS_SCORE}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sheet", type=Path, required=True, help="the sheet the experts returned")
    ap.add_argument("--key", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "eval" / "results" / "benchmark-arabic-scores.json")
    ap.add_argument("--scored-by", default="experts", help="role of the scorers (never a student)")
    ap.add_argument("--allow-missing", action="store_true")
    a = ap.parse_args(argv)
    try:
        key = json.loads(a.key.read_text(encoding="utf-8"))
        result = score(read_sheet(a.sheet), key, a.allow_missing)
    except (ScoreError, OSError, json.JSONDecodeError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    res = new_results("arabic_quality_check", subject={"benchmark": "week2-interviewer", "scored_by": a.scored_by,
                                                        "sheet": a.sheet.name, "key_sha256_of_sheet": key.get("sheet_sha256")})
    for mid, v in result["models"].items():
        if v["arabic_mean"] is not None:
            add_metric(res, "arabic_mean", v["arabic_mean"], "1-5", model_id=mid, n=v["n"])
        res["items"].append({"model_id": mid, **v})
    add_metric(res, "weak_arabic", result["weak_arabic"], "", rule=f"no model with mean >= {PASS_SCORE}")
    write_results(res, a.out)
    for mid, v in result["models"].items():
        print(f"{v['blind_label']} {mid:<45} Arabic {v['arabic_mean']}  (MSA {v['arabic_mean_msa']}, "
              f"Egyptian {v['arabic_mean_ar_eg']}, n={v['n']})")
    if result["weak_arabic"]:
        print(f"\nNo model reaches {PASS_SCORE}: add a fourth candidate and tell the sponsor now (guide, Wednesday).")
    print(f"\nwritten to {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
