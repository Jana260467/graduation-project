"""Checks on a grade record (proposed v1) that JSON Schema cannot express. Used with docs/week3/grading-design.md.

    cd eval && python -m harness.grade_checks --grade <grade.json> --session <session.json>

The rubric is course/AI201/rubric.json by default. Exit code 0 = no problem found. These checks prove that a record is
consistent and traceable. They do not prove that a score is right: examiners decide the mark.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .text_norm import normalize_arabic

ROOT = Path(__file__).resolve().parents[2]
RUBRIC = ROOT / "course/AI201/rubric.json"
MAX_SCORE = 4
REVIEW_SPREAD = 1          # rubric rule: a difference of more than 1 point needs human review
LOW_ASR_CONFIDENCE = 0.6   # PROPOSED, to be set from real recordings


def weighted_score(scores: dict[str, float], rubric: dict) -> float:
    """0-1. Example: C1..C4 = 4, 3, 3, 3 with weights 40/30/20/10 -> 0.85."""
    return round(sum(c["weight"] * scores[c["criterion_id"]] for c in rubric["criteria"]) / MAX_SCORE, 4)


def criterion_confidence(member_scores: list[float], asr_confidences: list[float | None]) -> float:
    """PROPOSED: agreement between graders x the weakest recognition confidence among the quoted turns."""
    agreement = 1 - (max(member_scores) - min(member_scores)) / MAX_SCORE
    known = [c for c in asr_confidences if c is not None]
    return round(agreement * min(known, default=1.0), 2)


def check_grade(grade: dict, session: dict, rubric: dict) -> list[str]:
    """Problems found (empty list = consistent). Assumes the record already passed its schema."""
    errs = []
    flags = set(grade["flags"])
    criteria = {c["criterion_id"]: c for c in grade["criteria"]}
    expected = [c["criterion_id"] for c in rubric["criteria"]]
    if grade["session_id"] != session["session_id"]:
        errs.append(f"grade is for {grade['session_id']}, session is {session['session_id']}")
    if grade["rubric_id"] != rubric["rubric_id"]:
        errs.append(f"rubric {grade['rubric_id']} is not {rubric['rubric_id']}")
    if sorted(c["criterion_id"] for c in grade["criteria"]) != sorted(expected):
        return errs + [f"criteria must be exactly {', '.join(expected)}, each once"]

    turns = {t["turn_index"]: t for t in session["turns"]}
    quoted_asr: dict[str, list] = {}
    for cid, c in criteria.items():
        if c["score"] > c["max_score"]:
            errs.append(f"{cid}: score {c['score']} is above {c['max_score']}")
        if not c["evidence_quotes"] and "no_answer" not in flags:
            errs.append(f"{cid}: no evidence quote")
        if "no_answer" in flags and c["score"] != 0:
            errs.append(f"{cid}: flag no_answer needs score 0")
        for q in c["evidence_quotes"]:
            t = turns.get(q["turn_index"])
            if t is None or t["speaker"] != "student":
                errs.append(f"{cid}: turn {q['turn_index']} is not a student turn")
                continue
            if grade["scope"] == "item" and t.get("item_id") != grade.get("item_id"):
                errs.append(f"{cid}: turn {q['turn_index']} answers another item")
            quote = normalize_arabic(q["quote"])
            if not quote or f" {quote} " not in f" {normalize_arabic(t['text'])} ":
                errs.append(f"{cid}: quote is not in turn {q['turn_index']}")
            quoted_asr.setdefault(cid, []).append(t.get("asr_confidence"))

    scores = {cid: c["score"] for cid, c in criteria.items()}
    total = grade["total"]
    if abs(total["score"] - sum(scores.values())) > 1e-6:
        errs.append(f"total.score {total['score']} is not the sum {sum(scores.values())}")
    if abs(total["max_score"] - sum(c["max_score"] for c in criteria.values())) > 1e-6:
        errs.append("total.max_score is not the sum of the criteria")
    if abs(grade["weighted_score"] - weighted_score(scores, rubric)) > 1e-3:
        errs.append(f"weighted_score {grade['weighted_score']} should be {weighted_score(scores, rubric)}")

    members = grade["council"]["members"]
    for cid, c in criteria.items():
        given = [m["criteria_scores"][cid] for m in members if cid in m.get("criteria_scores", {})]
        if len(given) != len(members):
            errs.append(f"{cid}: every council member needs a score")
            continue
        if max(given) - min(given) > REVIEW_SPREAD and "needs_human_review" not in flags:
            errs.append(f"{cid}: graders differ by more than {REVIEW_SPREAD}, flag needs_human_review is missing")
        want = criterion_confidence(given, quoted_asr.get(cid, []))
        if abs(c["confidence"] - want) > 0.011:
            errs.append(f"{cid}: confidence {c['confidence']} should be {want}")
    if abs(grade["confidence"] - min(c["confidence"] for c in criteria.values())) > 1e-6:
        errs.append("confidence is not the lowest criterion confidence")
    asr = [a for v in quoted_asr.values() for a in v if a is not None]
    if asr and min(asr) < LOW_ASR_CONFIDENCE and "low_asr_confidence" not in flags:
        errs.append("flag low_asr_confidence is missing")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grade", type=Path, required=True)
    ap.add_argument("--session", type=Path, required=True)
    ap.add_argument("--rubric", type=Path, default=RUBRIC)
    a = ap.parse_args(argv)
    errs = check_grade(*(json.loads(p.read_text(encoding="utf-8")) for p in (a.grade, a.session, a.rubric)))
    for e in errs:
        print(f"PROBLEM {e}")
    print("grade record is consistent" if not errs else f"{len(errs)} problem(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
