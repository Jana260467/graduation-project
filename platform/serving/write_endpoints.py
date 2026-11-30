"""Fill contract #3 (model endpoints) from the LIVE vLLM service, so nobody types addresses by hand.

    python platform/serving/write_endpoints.py --base-url http://10.0.0.11:8000/v1 --spark spark-1 \
        --address 10.0.0.11 --out contracts/examples/model_endpoints.v0.example.json
Asks /v1/models for the served model and its max context, then validates against the schema.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "contracts"))
from validate import validate  # noqa: E402


def build(base_url: str, spark: str, address: str | None, existing: dict | None, owner: str,
          gpu_util: float, api_key: str | None) -> dict:
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    data = requests.get(f"{base_url.rstrip('/')}/models", headers=headers, timeout=10).json()["data"]
    m = data[0]
    u = urlparse(base_url)
    service = {
        "service": "interviewer-llm", "kind": "llm", "spark": spark,
        "address": address or u.hostname, "port": u.port or 80, "base_url": base_url.rstrip("/"),
        "api": "openai-chat", "model_name": m.get("root") or m["id"], "served_model_name": m["id"],
        "engine": "vllm", "precision": "bf16",
        "limits": {"max_context_tokens": int(m.get("max_model_len") or 32768), "max_output_tokens": 1024,
                   "max_concurrent_requests": 8, "timeout_s": 60, "gpu_memory_utilization": gpu_util},
        "health_path": "/health", "auth": "bearer" if api_key else "none", "status": "running", "owner": owner,
    }
    others = [s for s in (existing or {}).get("services", []) if s["service"] != "interviewer-llm"]
    doc = {"contract": "model_endpoints", "version": "0.1.0",
           "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
           "services": [service] + others}
    validate(doc)
    return doc


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--spark", default="spark-1", choices=["spark-1", "spark-2"])
    ap.add_argument("--address")
    ap.add_argument("--owner", default="Student 3 (Team 2 lead)")
    ap.add_argument("--gpu-util", type=float, default=0.80)
    ap.add_argument("--out", type=Path, default=ROOT / "contracts/examples/model_endpoints.v0.example.json")
    a = ap.parse_args(argv)
    existing = json.loads(a.out.read_text(encoding="utf-8")) if a.out.exists() else None
    doc = build(a.base_url, a.spark, a.address, existing, a.owner, a.gpu_util, os.environ.get("VLLM_API_KEY"))
    a.out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    s = doc["services"][0]
    print(f"contract #3 updated: {s['service']} -> {s['base_url']}  model={s['served_model_name']}  ({a.out})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
