"""Make the blind Arabic-scoring sheet for the experts (Week 2, Student 1).

Takes the benchmark results files of the candidate models (one per model, from run.py) and writes:

* a CSV sheet (UTF-8 with BOM, opens in Excel with Arabic shown) with one row per (prompt, model), rows
  shuffled, models labelled only "A", "B", "C"; model names that appear inside answers are redacted;
* a key file (which label is which model, and the shuffle seed). The key stays with Student 1 and is
  committed only after the experts return the sheet. The default key folder eval/benchmark/private/ is
  git-ignored.

    python eval/benchmark/blind.py eval/results/benchmark-*.json \
        --sheet eval/results/blind-sheet-week2.csv --key eval/benchmark/private/blind-key-week2.json
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import secrets
import string
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT / "eval") not in sys.path:
    sys.path.insert(0, str(ROOT / "eval"))
from benchmark.prompts import PROMPTS_PATH, load_prompts, render_user  # noqa: E402

SCORE_COLUMNS = ["arabic_1_5", "expert_comment"]
SHEET_COLUMNS = ["row_id", "model_label", "prompt_id", "variety", "turn_type", "prompt", "answer"] + SCORE_COLUMNS
# Words that would reveal a model family. Model-ID parts are added at run time.
FAMILY_WORDS = ["qwen", "gemma", "gemini", "jais", "allam", "llama", "gpt", "openai", "chatgpt", "google",
                "deepmind", "alibaba", "meta", "cohere", "command", "mistral", "deepseek", "inception", "g42",
                "sdaia", "humain", "anthropic", "claude", "كوين", "جيما", "جيميني", "جوجل", "علي بابا", "لاما"]
REDACTED = "[نموذج]"
DEFAULT_KEY = HERE / "private" / "blind-key-week2.json"


class BlindError(RuntimeError):
    pass


def identifying_words(model_ids: list[str]) -> list[str]:
    words = set(FAMILY_WORDS)
    for mid in model_ids:
        words.add(mid.lower())
        for part in re.split(r"[/\-_.:]+", mid.lower()):
            if len(part) >= 3 and not part.isdigit() and not re.fullmatch(r"\d+b|it|chat|instruct|preview|family|16k|a3b", part):
                words.add(part)
    return sorted(words, key=len, reverse=True)


def redact(text: str, words: list[str]) -> tuple[str, int]:
    count = 0
    for w in words:
        pattern = re.compile(re.escape(w), re.I) if not w.isascii() else re.compile(rf"(?<![A-Za-z]){re.escape(w)}(?![A-Za-z])", re.I)
        text, n = pattern.subn(REDACTED, text)
        count += n
    return text, count


def make_sheet(results_files: list[Path], sheet_path: Path, key_path: Path, seed: int | None = None,
               prompts_path: Path = PROMPTS_PATH) -> dict:
    if not 2 <= len(results_files) <= 26:
        raise BlindError("give the results files of 2 or more models (one file per model)")
    prompts = {p["prompt_id"]: p for p in load_prompts(prompts_path)}
    runs = []
    for f in results_files:
        doc = json.loads(Path(f).read_text(encoding="utf-8"))
        if doc.get("component") != "interviewer_benchmark":
            raise BlindError(f"{f} is not an interviewer_benchmark results file")
        runs.append((Path(f), doc))
    model_ids = [d["subject"]["model_id"] for _, d in runs]
    if len(set(model_ids)) != len(model_ids):
        raise BlindError(f"the same model appears twice: {model_ids}")
    words = identifying_words(model_ids)

    seed = seed if seed is not None else secrets.randbits(32)
    rng = random.Random(seed)
    labels = list(string.ascii_uppercase[:len(runs)])
    rng.shuffle(labels)
    label_of = {mid: lab for mid, lab in zip(model_ids, labels)}

    rows, redactions = [], 0
    for (f, doc), mid in zip(runs, model_ids):
        for it in doc["items"]:
            p = prompts.get(it["prompt_id"])
            if p is None:
                raise BlindError(f"{f}: prompt {it['prompt_id']} is not in {prompts_path.name}")
            answer, n = redact(it.get("answer") or f"(no answer: {it.get('error', 'empty')})", words)
            redactions += n
            rows.append({"model_label": label_of[mid], "prompt_id": p["prompt_id"], "variety": p["variety"],
                         "turn_type": p["turn_type"], "prompt": render_user(p), "answer": answer, "_model": mid})
    rng.shuffle(rows)
    for i, r in enumerate(rows, 1):
        r["row_id"] = f"R{i:03d}"

    sheet_path = Path(sheet_path)
    sheet_path.parent.mkdir(parents=True, exist_ok=True)
    with sheet_path.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=SHEET_COLUMNS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({**r, **{c: "" for c in SCORE_COLUMNS}})
    sheet_bytes = sheet_path.read_bytes()
    leaked = [m for m in model_ids if m.lower() in sheet_bytes.decode("utf-8-sig").lower()]
    if leaked:  # should be impossible after redaction; refuse to hand out a non-blind sheet
        sheet_path.unlink()
        raise BlindError(f"sheet still contains model names {leaked}; not written")

    key = {"format": "blind_key", "version": "0.1.0", "seed": seed,
           "sheet": str(sheet_path.name), "sheet_sha256": hashlib.sha256(sheet_bytes).hexdigest(),
           "labels": {label_of[mid]: {"model_id": mid, "results_file": str(f), "run_id": d["run_id"]}
                      for (f, d), mid in zip(runs, model_ids)},
           "rows": {r["row_id"]: r["model_label"] for r in rows}, "redactions": redactions}
    key_path = Path(key_path)
    key_path.parent.mkdir(parents=True, exist_ok=True)
    key_path.write_text(json.dumps(key, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return key


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", nargs="+", type=Path, help="one benchmark results file per model")
    ap.add_argument("--sheet", type=Path, default=ROOT / "eval" / "results" / "blind-sheet-week2.csv")
    ap.add_argument("--key", type=Path, default=DEFAULT_KEY)
    ap.add_argument("--seed", type=int, help="fix the shuffle (tests only; leave empty for a real sheet)")
    a = ap.parse_args(argv)
    try:
        key = make_sheet(a.results, a.sheet, a.key, a.seed)
    except (BlindError, OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print(f"sheet: {a.sheet}  ({len(key['rows'])} rows, labels {', '.join(sorted(key['labels']))}, "
          f"{key['redactions']} model names redacted)")
    print(f"key:   {a.key}  -> keep it private until the experts return the sheet")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
