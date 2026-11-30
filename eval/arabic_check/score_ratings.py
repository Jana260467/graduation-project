"""Arabic quality check, step 2: turn the expert-filled ratings sheet into a harness results file.

    python eval/arabic_check/score_ratings.py --sheet eval/arabic_check/ratings_sheet.csv \
        --expert "Expert A" --out eval/results/arabic-check.json
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # eval/
from harness.results import add_metric, new_results, write_results  # noqa: E402

CRITERIA = ["fluency_1_5", "correctness_1_5", "dialect_fit_1_5", "instruction_following_1_5"]


def score(rows: list[dict], expert: str) -> dict:
    res = new_results("arabic_quality_check", subject={"models": sorted({r["model_id"] for r in rows})},
                      environment={"expert": expert, "prompts": len({r["prompt_id"] for r in rows})})
    per_model: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    missing = 0
    for r in rows:
        vals = {}
        for c in CRITERIA:
            v = (r.get(c) or "").strip()
            if not v:
                missing += 1
                continue
            x = float(v)
            if not 1 <= x <= 5:
                raise ValueError(f"{r['model_label']}/{r['prompt_id']}: {c}={x} is outside 1-5")
            vals[c] = x
            per_model[r["model_id"]][c].append(x)
        res["items"].append({"model_id": r["model_id"], "prompt_id": r["prompt_id"], "variety": r["variety"],
                             "task": r["task"], "ratings": vals, "comment": r.get("expert_comment", "")})
    for model_id, crit in sorted(per_model.items()):
        means = {c: round(mean(v), 2) for c, v in crit.items()}
        overall = round(mean(means.values()), 2)
        add_metric(res, f"{model_id}:overall_1_5", overall, "1-5", per_criterion=means)
    add_metric(res, "missing_ratings", missing, "count")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sheet", type=Path, required=True)
    ap.add_argument("--expert", required=True, help="expert's role/initials (no personal data)")
    ap.add_argument("--out", type=Path, default=Path("eval/results/arabic-check.json"))
    args = ap.parse_args(argv)
    with args.sheet.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    res = score(rows, args.expert)
    write_results(res, args.out)
    for m in res["metrics"]:
        print(f"{m['name']:<45} {m['value']}")
    print(f"\nresults written to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
