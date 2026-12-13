"""Run the evaluation harness over a folder of session exports.

    python -m harness.run --input eval/sample_exports --output eval/results/eval-run.json
(run from the eval/ folder, or use the VS Code task "Eval: run harness on samples")
"""
from __future__ import annotations

import argparse
import platform as _platform
import socket
from pathlib import Path

from . import __version__
from .loader import load_exports
from .metrics import grade_agreement, latency_summary, question_stacking_rate, wer
from .results import add_metric, new_results, write_results
from .text_norm import normalize_arabic


def _safe_wer(refs: list[str], hyps: list[str]) -> float | None:
    """WER, or None when no reference has words (contract #6 allows empty reference texts)."""
    if not any(normalize_arabic(r) for r in refs):
        return None
    return round(wer(refs, hyps), 4)


def evaluate(exports: list[dict]) -> dict:
    res = new_results(
        "eval_harness",
        subject={"interviewer_models": sorted({e["session"]["versions"]["interviewer_model"] for e in exports}),
                 "asr_versions": sorted({e["session"]["versions"]["asr_version"] for e in exports})},
        environment={"host": socket.gethostname(), "python": _platform.python_version(), "harness": __version__},
    )
    all_refs, all_hyps, examiner_texts, ttft, system_scores, expert_scores = [], [], [], [], [], []
    for exp in exports:
        s = exp["session"]
        turns = {t["turn_index"]: t for t in s["turns"]}
        refs = exp["references"].get("transcripts", [])
        s_refs = [r["text"] for r in refs if r["turn_index"] in turns]
        s_hyps = [turns[r["turn_index"]]["text"] for r in refs if r["turn_index"] in turns]
        all_refs += s_refs
        all_hyps += s_hyps
        ex = [t["text"] for t in s["turns"] if t["speaker"] == "examiner"]
        examiner_texts += ex
        ttft += [t["latency"]["llm_ttft_ms"] for t in s["turns"] if t.get("latency", {}).get("llm_ttft_ms") is not None]

        # grade agreement: system item grade vs mean expert grade for the same item
        item = {}
        for g in exp.get("grades", []):
            if g["scope"] == "item" and g.get("item_id"):
                item[g["item_id"]] = g["total"]["score"] / g["total"]["max_score"]
        experts: dict[str, list[float]] = {}
        for eg in exp["references"].get("expert_grades", []):
            experts.setdefault(eg["item_id"], []).append(eg["score"] / eg["max_score"])
        for item_id, sys_score in item.items():
            if item_id in experts:
                system_scores.append(sys_score)
                expert_scores.append(sum(experts[item_id]) / len(experts[item_id]))

        res["items"].append({
            "export_id": exp["export_id"],
            "session_id": s["session_id"],
            "student_turns": sum(1 for t in s["turns"] if t["speaker"] == "student"),
            "examiner_turns": len(ex),
            "wer": _safe_wer(s_refs, s_hyps),
        })

    add_metric(res, "sessions", len(exports))
    overall_wer = _safe_wer(all_refs, all_hyps)
    if overall_wer is not None:
        add_metric(res, "wer", overall_wer, "ratio", n_utterances=sum(1 for r in all_refs if r.strip()))
    add_metric(res, "question_stacking_rate", round(question_stacking_rate(examiner_texts), 4), "ratio")
    if ttft:
        add_metric(res, "llm_ttft", latency_summary(ttft), "ms")
    if system_scores:
        add_metric(res, "grade_agreement", grade_agreement(system_scores, expert_scores), "normalised score")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True, type=Path, help="folder with one contract #6 JSON per session")
    ap.add_argument("--output", type=Path, default=Path("results/eval-run.json"))
    args = ap.parse_args(argv)
    res = evaluate(load_exports(args.input))
    write_results(res, args.output)
    for m in res["metrics"]:
        print(f"{m['name']:<24} {m['value']} {m.get('unit', '')}")
    print(f"\nresults written to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
