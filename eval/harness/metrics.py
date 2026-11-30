"""Metrics for the evaluation harness."""
from __future__ import annotations

from statistics import mean, median

from .text_norm import normalize_arabic


def _edit_distance(ref: list[str], hyp: list[str]) -> int:
    prev = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        cur = [i] + [0] * len(hyp)
        for j, h in enumerate(hyp, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (r != h))
        prev = cur
    return prev[-1]


def wer(references: list[str], hypotheses: list[str], normalize: bool = True) -> float:
    """Corpus word error rate. Uses jiwer when installed, else a built-in edit distance."""
    if len(references) != len(hypotheses):
        raise ValueError("references and hypotheses must have the same length")
    if normalize:
        references = [normalize_arabic(r) for r in references]
        hypotheses = [normalize_arabic(h) for h in hypotheses]
    pairs = [(r, h) for r, h in zip(references, hypotheses) if r.strip()]
    if not pairs:
        raise ValueError("no non-empty reference")
    try:
        import jiwer

        return float(jiwer.wer([r for r, _ in pairs], [h for _, h in pairs]))
    except ImportError:  # pragma: no cover - fallback path
        errors = sum(_edit_distance(r.split(), h.split()) for r, h in pairs)
        return errors / sum(len(r.split()) for r, _ in pairs)


def question_stacking_rate(examiner_texts: list[str]) -> float:
    """Share of examiner turns that ask more than one question (lesson from the voice-AI paper)."""
    if not examiner_texts:
        return 0.0
    stacked = sum(1 for t in examiner_texts if t.count("?") + t.count("؟") > 1)
    return stacked / len(examiner_texts)


def grade_agreement(system: list[float], expert: list[float]) -> dict:
    """Mean absolute error between system and expert scores (both already 0-1 normalised)."""
    if len(system) != len(expert) or not system:
        raise ValueError("need equal, non-empty lists")
    diffs = [abs(s - e) for s, e in zip(system, expert)]
    return {"mae": mean(diffs), "max_abs_diff": max(diffs), "n": len(diffs)}


def latency_summary(values_ms: list[int]) -> dict:
    if not values_ms:
        return {}
    ordered = sorted(values_ms)
    p95 = ordered[min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))]
    return {"mean_ms": mean(ordered), "median_ms": median(ordered), "p95_ms": p95, "n": len(ordered)}
