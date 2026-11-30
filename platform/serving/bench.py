"""Serving numbers (Student 3): time to first token, tokens per second and GPU memory
for the default model on Spark 1, written in the harness results format.

    python platform/serving/bench.py --base-url http://SPARK1:8000/v1 --model Qwen/Qwen3-32B \
        --runs 5 --out eval/results/serving-spark1.json
"""
from __future__ import annotations

import argparse
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path
from statistics import mean, median

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "eval"))
from harness.results import add_metric, new_results, write_results  # noqa: E402
from openai_stream import stream_chat  # noqa: E402

PROMPT = [{"role": "system", "content": "أنت ممتحن شفهي جامعي."},
          {"role": "user", "content": "اشرح في خمس جمل الفرق بين جدول التجزئة والشجرة الثنائية المتوازنة، ثم اسأل الطالب سؤالًا واحدًا."}]


def gpu_memory() -> dict:
    """nvidia-smi on THIS machine (run the bench on Spark 1 itself to fill this in)."""
    if not shutil.which("nvidia-smi"):
        return {"note": "nvidia-smi not found on this host"}
    out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.used,memory.total", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True, check=False).stdout.strip()
    if not out:
        return {"note": "nvidia-smi returned nothing"}
    name, used, total = [x.strip() for x in out.splitlines()[0].split(",")]
    return {"gpu": name, "memory_used_mib": used, "memory_total_mib": total}


def bench(base_url: str, model: str, runs: int, max_tokens: int, api_key: str | None) -> dict:
    models = requests.get(f"{base_url.rstrip('/')}/models", timeout=10).json()
    served = [m["id"] for m in models.get("data", [])]
    res = new_results("serving_benchmark", subject={"model_id": model, "base_url": base_url, "served_models": served},
                      environment={"client_host": socket.gethostname(), **gpu_memory()})
    stream_chat(base_url, model, PROMPT, max_tokens=8, api_key=api_key)  # warm-up
    ttfts, tps = [], []
    for i in range(runs):
        r = stream_chat(base_url, model, PROMPT, max_tokens=max_tokens, api_key=api_key)
        ttfts.append(r.ttft_s * 1000)
        tps.append(r.tokens_per_s)
        res["items"].append({"run": i + 1, "ttft_ms": round(r.ttft_s * 1000, 1), "total_s": round(r.total_s, 3),
                             "completion_tokens": r.completion_tokens, "tokens_per_s": round(r.tokens_per_s, 2)})
        print(f"run {i + 1}: TTFT {r.ttft_s * 1000:7.1f} ms  {r.tokens_per_s:6.1f} tok/s  {r.completion_tokens} tokens")
    add_metric(res, "ttft_median", round(median(ttfts), 1), "ms")
    add_metric(res, "ttft_mean", round(mean(ttfts), 1), "ms")
    add_metric(res, "tokens_per_s_mean", round(mean(tps), 2), "tok/s")
    add_metric(res, "runs", runs)
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--max-tokens", type=int, default=256)
    ap.add_argument("--out", type=Path, default=Path("eval/results/serving.json"))
    a = ap.parse_args(argv)
    res = bench(a.base_url, a.model, a.runs, a.max_tokens, os.environ.get("VLLM_API_KEY"))
    write_results(res, a.out)
    print(f"\nresults written to {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
