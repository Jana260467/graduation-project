"""Arabic quality check, step 1: ask every candidate model every Arabic prompt.

Writes a ratings sheet (CSV, UTF-8 with BOM so Excel shows Arabic) that the Arabic
expert fills in: one row per (model, prompt) with empty rating columns.

    python eval/arabic_check/run_check.py --models eval/arabic_check/models.json \
        --out eval/arabic_check/ratings_sheet.csv
Set VLLM_API_KEY if the server uses --api-key.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
SYSTEM = ("أنت ممتحن شفهي جامعي مهذب. أجب بالعربية فقط إلا للمصطلحات التقنية، "
          "والتزم بالتعليمات حرفيًا.")
RATING_COLUMNS = ["fluency_1_5", "correctness_1_5", "dialect_fit_1_5", "instruction_following_1_5", "expert_comment"]


def load_prompts(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def ask(base_url: str, model_id: str, prompt: str, api_key: str | None, timeout: float = 120) -> tuple[str, float]:
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    body = {"model": model_id, "temperature": 0.3, "max_tokens": 400,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]}
    t0 = time.perf_counter()
    r = requests.post(f"{base_url.rstrip('/')}/chat/completions", json=body, headers=headers, timeout=timeout)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip(), time.perf_counter() - t0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", type=Path, default=HERE / "models.json")
    ap.add_argument("--prompts", type=Path, default=HERE / "prompts.jsonl")
    ap.add_argument("--out", type=Path, default=HERE / "ratings_sheet.csv")
    args = ap.parse_args(argv)

    models = json.loads(args.models.read_text(encoding="utf-8"))["models"]
    prompts = load_prompts(args.prompts)
    api_key = os.environ.get("VLLM_API_KEY")
    with args.out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["model_label", "model_id", "prompt_id", "variety", "task", "prompt", "answer", "latency_s"] + RATING_COLUMNS)
        for m in models:
            for p in prompts:
                try:
                    answer, secs = ask(m["base_url"], m["model_id"], p["prompt"], api_key)
                except Exception as e:  # keep going; the expert sees the error
                    answer, secs = f"ERROR: {e}", 0.0
                print(f"[{m['label']}] {p['prompt_id']} {secs:.1f}s")
                w.writerow([m["label"], m["model_id"], p["prompt_id"], p["variety"], p["task"], p["prompt"], answer, f"{secs:.2f}"] + [""] * len(RATING_COLUMNS))
    print(f"\nRatings sheet: {args.out}  -> give it to the Arabic expert, then run score_ratings.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
