"""Voice-agent LLM smoke test (Student 4): the agent side talks to vLLM on Spark 1.

Sends one Arabic examiner turn to the model, streams the reply, and prints the reply,
time to first token and tokens/second. Exit code 0 = the agent can reach the model.

    python platform/agent/llm_smoke.py --base-url http://SPARK1:8000/v1 --model Qwen/Qwen3-32B \
        | tee platform/agent/llm_smoke-output-$(date +%F).txt
Optional: --results eval/results/agent-smoke.json writes the harness results format.
"""
from __future__ import annotations

import argparse
import os
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "platform" / "serving"))
sys.path.insert(0, str(ROOT / "eval"))
from openai_stream import stream_chat  # noqa: E402

SYSTEM = ("أنت ممتحن شفهي في مقرر AI201 (مقدمة في الذكاء الاصطناعي). تكلّم بالعربية بهدوء، "
          "واسأل سؤالًا واحدًا فقط في كل دور.")
USER = "ابدأ الامتحان: رحّب بالطالب في جملة واحدة ثم اسأله سؤالًا واحدًا عن خوارزمية A*."


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", default=os.environ.get("VLLM_BASE_URL", "http://127.0.0.1:8000/v1"))
    ap.add_argument("--model", default=os.environ.get("VLLM_MODEL"), required=os.environ.get("VLLM_MODEL") is None)
    ap.add_argument("--max-tokens", type=int, default=120)
    ap.add_argument("--results", type=Path, help="optional harness results file to write")
    a = ap.parse_args(argv)

    print(f"llm_smoke  {datetime.now(timezone.utc).isoformat(timespec='seconds')}  host={socket.gethostname()}")
    print(f"endpoint   {a.base_url}  model={a.model}")
    try:
        r = stream_chat(a.base_url, a.model, [{"role": "system", "content": SYSTEM}, {"role": "user", "content": USER}],
                        max_tokens=a.max_tokens, api_key=os.environ.get("VLLM_API_KEY"))
    except Exception as e:
        print(f"FAILED: cannot get a reply from {a.base_url}: {e}")
        return 1
    print(f"reply      {r.text}")
    print(f"TTFT       {r.ttft_s * 1000:.0f} ms")
    print(f"speed      {r.tokens_per_s:.1f} tokens/s  ({r.completion_tokens} tokens in {r.total_s:.2f} s)")
    if a.results:
        from harness.results import add_metric, new_results, write_results
        res = new_results("agent_smoke_test", {"model_id": a.model, "base_url": a.base_url}, {"host": socket.gethostname()})
        add_metric(res, "ttft", round(r.ttft_s * 1000, 1), "ms")
        add_metric(res, "tokens_per_s", round(r.tokens_per_s, 2), "tok/s")
        res["items"].append({"reply": r.text})
        write_results(res, a.results)
        print(f"results    {a.results}")
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
