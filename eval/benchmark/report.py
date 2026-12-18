"""Fill the benchmark table in docs/benchmark-week2.md from the results files (Week 2, Student 1).

Every number in the table is read from a results file and links to it ("measured, not claimed"). A
measure that has no file stays "not measured". Results that were not produced on Spark 1 are marked.

    python eval/benchmark/report.py eval/results/benchmark-*.json \
        --scores eval/results/benchmark-arabic-scores.json --doc docs/benchmark-week2.md
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DOC = ROOT / "docs" / "benchmark-week2.md"
START, END = "<!-- BENCHMARK-TABLE:START -->", "<!-- BENCHMARK-TABLE:END -->"
NOT_MEASURED = "not measured"
MEASURES = [
    ("Arabic quality, experts, blind (1-5)", None),
    ("Valid turn decisions, no guided decoding (%)", "turn_decision_valid_pct"),
    ("Time to first token, median (ms)", "ttft_median"),
    ("Tokens per second, mean", "tokens_per_s_mean"),
    ("Memory on the Spark, peak used (MiB)", "memory_peak_used"),
]


def _metric(doc: dict, name: str):
    for m in doc.get("metrics", []):
        if m["name"] == name:
            return m
    return None


def build_table(results: list[tuple[Path, dict]], scores: tuple[Path, dict] | None, doc_dir: Path) -> str:
    def link(path: Path) -> str:
        return Path(os.path.relpath(Path(path).resolve(), doc_dir.resolve())).as_posix()

    models = [d["subject"]["model_id"] for _, d in results]
    header = "| Measure | " + " | ".join(f"`{m}`" for m in models) + " |"
    lines = [header, "|---|" + "---|" * len(models)]
    arabic = {}
    if scores:
        spath, sdoc = scores
        for m in sdoc.get("metrics", []):
            if m["name"] == "arabic_mean":
                arabic[m["model_id"]] = f"[{m['value']}]({link(spath)}) (n={m.get('n')})"
    for title, name in MEASURES:
        cells = []
        for path, d in results:
            if name is None:
                cells.append(arabic.get(d["subject"]["model_id"], NOT_MEASURED))
                continue
            m = _metric(d, name)
            if m is None:
                cells.append(NOT_MEASURED)
            else:
                extra = f" ({m['method']})" if m.get("method") else ""
                cells.append(f"[{m['value']}]({link(path)}){extra}")
        lines.append(f"| {title} | " + " | ".join(cells) + " |")
    notes = []
    for path, d in results:
        env = d.get("environment", {})
        host = env.get("host_label")
        if host != "spark-1":
            notes.append(f"- ⚠️ `{d['subject']['model_id']}`: produced on `{host or 'unknown host'}`, not Spark 1 — "
                         "rehearsal only, does not count for the exit item.")
        s = env.get("settings", {})
        notes.append(f"- `{d['subject']['model_id']}`: run `{d['run_id']}`, vLLM `{env.get('vllm_version') or 'unknown'}`, "
                     f"temperature {s.get('temperature')}, max_tokens {s.get('max_tokens')}, seed {s.get('seed')}, "
                     f"extra_body `{json.dumps(s.get('extra_body', {}))}`, guided decoding {s.get('guided_decoding')}.")
    settings = {json.dumps({k: v for k, v in d.get("environment", {}).get("settings", {}).items()
                            if k in ("temperature", "max_tokens", "top_p", "seed", "policy_version", "prompts")},
                           sort_keys=True) for _, d in results}
    if len(settings) > 1:
        notes.append("- ⚠️ The models were NOT run with the same settings (fairness rule 2). Re-run before comparing.")
    return "\n".join(lines + [""] + notes)


def update_doc(doc_path: Path, table: str) -> None:
    text = doc_path.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise ValueError(f"{doc_path} has no {START} ... {END} markers")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    doc_path.write_text(f"{head}{START}\n{table}\n{END}{tail}", encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", nargs="+", type=Path, help="benchmark results files, one per model, in column order")
    ap.add_argument("--scores", type=Path, help="Arabic scores file from score.py")
    ap.add_argument("--doc", type=Path, default=DOC)
    ap.add_argument("--print", action="store_true", help="print the table instead of writing the document")
    a = ap.parse_args(argv)
    try:
        results = [(p, json.loads(p.read_text(encoding="utf-8"))) for p in a.results]
        bad = [str(p) for p, d in results if d.get("component") != "interviewer_benchmark"]
        if bad:
            raise ValueError(f"not interviewer_benchmark results: {bad}")
        scores = (a.scores, json.loads(a.scores.read_text(encoding="utf-8"))) if a.scores else None
        table = build_table(results, scores, a.doc.parent)
        if a.print:
            print(table)
        else:
            update_doc(a.doc, table)
            print(f"table updated in {a.doc}")
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
