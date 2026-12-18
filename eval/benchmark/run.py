"""Interviewer-model benchmark runner (Week 2, Student 1).

Sends the same 30 AI201 interviewer prompts to ONE candidate model served by vLLM, streamed, and records
the guide's machine-measured columns:

    time to first token (TTFT)   - first *content* token, i.e. what the student waits for
    tokens per second            - output tokens after the first one / generation time
    memory on the Spark          - sampled during the run (nvidia-smi, else /proc/meminfo on unified memory)
    % valid turn decisions       - answers that are a valid contract #1 turn decision, WITHOUT guided decoding

The fifth measure, Arabic quality 1-5, is scored blind by the experts from the sheet that blind.py makes.

Run it ON Spark 1, once per candidate, with the same settings:

    python eval/benchmark/run.py --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-32B \
        --host-label spark-1 --extra-body '{"chat_template_kwargs": {"enable_thinking": false}}'

Rehearse anywhere with the mock server:
    python platform/serving/mock_vllm.py --port 8000
    python eval/benchmark/run.py --base-url http://127.0.0.1:8000/v1 --model mock/arabic-examiner --out eval/results/local-bench-mock.json
Set VLLM_API_KEY if the server was started with --api-key.
"""
from __future__ import annotations

import argparse
import json
import os
import platform as _platform
import re
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median

import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "eval", ROOT / "platform" / "serving", ROOT / "contracts"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from benchmark.memory import MemorySampler  # noqa: E402
from benchmark.prompts import PROMPTS_PATH, build_messages, check_prompt, load_prompts, system_prompts  # noqa: E402
from benchmark.turn_check import check_turn  # noqa: E402
from harness.results import add_metric, new_results, write_results  # noqa: E402
from openai_stream import stream_chat  # noqa: E402

# Request fields that switch on guided / structured decoding in vLLM (current and removed-in-0.12 names).
# Fairness rule 4: compliance is measured without them, otherwise every model scores 100%.
GUIDED_KEYS = {"structured_outputs", "response_format", "guided_json", "guided_regex", "guided_choice",
               "guided_grammar", "guided_whitespace_pattern", "guided_decoding_backend", "structural_tag"}
RUNNER_VERSION = "0.1.0"


class BenchmarkError(RuntimeError):
    """A problem that stops the run before any prompt is sent (bad input, server down, model not served)."""


def check_extra_body(extra: dict) -> dict:
    bad = sorted(GUIDED_KEYS & extra.keys())
    if bad:
        raise BenchmarkError(f"extra-body may not switch on guided decoding ({', '.join(bad)}): "
                             "turn-decision compliance must be measured without it")
    for k in ("model", "messages", "stream", "temperature", "max_tokens", "seed", "top_p"):
        if k in extra:
            raise BenchmarkError(f"set '{k}' with its own option, not in --extra-body, so it is recorded")
    return extra


def _percentile(values: list[float], q: float) -> float:
    s = sorted(values)
    if not s:
        return float("nan")
    k = (len(s) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def server_info(base_url: str, api_key: str | None, timeout: float = 10) -> dict:
    """Served model IDs (/v1/models) and the vLLM version (/version, if the server has it)."""
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    try:
        r = requests.get(f"{base_url.rstrip('/')}/models", headers=headers, timeout=timeout)
        r.raise_for_status()
        served = [m["id"] for m in r.json().get("data", [])]
    except (requests.RequestException, ValueError, KeyError) as e:
        raise BenchmarkError(f"cannot list models at {base_url}/models: {e}") from e
    version = None
    root = re.sub(r"/v1/?$", "", base_url.rstrip("/"))
    try:
        v = requests.get(f"{root}/version", headers=headers, timeout=timeout)
        if v.ok:
            version = v.json().get("version")
    except (requests.RequestException, ValueError):
        pass
    return {"served_models": served, "vllm_version": version}


def slug(model_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9.]+", "-", model_id).strip("-").lower()


def run_benchmark(base_url: str, model: str, *, prompts_path: Path = PROMPTS_PATH, temperature: float = 0.2,
                  max_tokens: int = 400, top_p: float = 1.0, seed: int = 2027, extra_body: dict | None = None,
                  memory_method: str = "auto", host_label: str | None = None, run_label: str | None = None,
                  api_key: str | None = None, timeout: float = 180, limit: int | None = None,
                  warmup: int = 1, log=print) -> dict:
    extra_body = check_extra_body(dict(extra_body or {}))
    prompts = load_prompts(prompts_path)
    problems = [e for p in prompts for e in check_prompt(p)]
    if problems:
        raise BenchmarkError("prompt file has problems: " + "; ".join(problems))
    if limit:
        prompts = prompts[:limit]
    info = server_info(base_url, api_key)
    if model not in info["served_models"]:
        raise BenchmarkError(f"model '{model}' is not served at {base_url} (served: {info['served_models']})")

    sp = system_prompts()
    settings = {"temperature": temperature, "max_tokens": max_tokens, "top_p": top_p, "seed": seed,
                "extra_body": extra_body, "guided_decoding": False, "stream": True,
                "policy_version": sp["policy_version"], "prompts_file": str(Path(prompts_path).name),
                "prompts": len(prompts), "runner_version": RUNNER_VERSION}
    res = new_results("interviewer_benchmark",
                      subject={"model_id": model, "base_url": base_url, "run_label": run_label,
                               "served_models": info["served_models"]},
                      environment={"host_label": host_label, "client_host": socket.gethostname(),
                                   "python": _platform.python_version(), "vllm_version": info["vllm_version"],
                                   "settings": settings})
    body_extra = {"top_p": top_p, "seed": seed, **extra_body}

    for _ in range(max(0, warmup)):  # first request pays model/graph warm-up; not counted
        try:
            stream_chat(base_url, model, build_messages(prompts[0], sp), max_tokens=8, temperature=temperature,
                        api_key=api_key, timeout=timeout, extra_body=body_extra)
        except requests.RequestException as e:
            log(f"warm-up failed: {e}")

    ttfts, tps = [], []
    td_total = td_strict = td_lenient = td_action_ok = 0
    failed = 0
    with MemorySampler(memory_method) as mem:
        for p in prompts:
            row = {k: p[k] for k in ("prompt_id", "outcome_id", "variety", "turn_type", "expects_turn_decision", "item_id")}
            try:
                r = stream_chat(base_url, model, build_messages(p, sp), max_tokens=max_tokens,
                                temperature=temperature, api_key=api_key, timeout=timeout, extra_body=body_extra)
            except (requests.RequestException, ValueError) as e:  # keep going; the row records the error
                failed += 1
                row.update(error=f"{type(e).__name__}: {e}", answer="")
                res["items"].append(row)
                log(f"{p['prompt_id']}: ERROR {e}")
                continue
            first_any = r.ttft_any_s if r.ttft_any_s is not None else r.ttft_s
            # tokens/s from the first token of ANY kind: completion_tokens also counts reasoning tokens
            gen_s = r.total_s - first_any
            tok_s = (r.completion_tokens - 1) / gen_s if gen_s > 0 and r.completion_tokens > 1 else 0.0
            row.update(answer=r.text, ttft_ms=round(r.ttft_s * 1000, 1), ttft_any_ms=round(first_any * 1000, 1),
                       total_s=round(r.total_s, 3), completion_tokens=r.completion_tokens,
                       prompt_tokens=r.prompt_tokens, tokens_per_s=round(tok_s, 2),
                       finish_reason=r.finish_reason, reasoning_chars=len(r.reasoning_text))
            if r.text:
                ttfts.append(r.ttft_s * 1000)
            if tok_s > 0:
                tps.append(tok_s)
            if p["expects_turn_decision"]:
                td_total += 1
                chk = check_turn(r.text, p, model, sp["policy_version"], latency_ms=round(r.total_s * 1000))
                acceptable = chk.action in (p.get("acceptable_actions") or [])
                td_strict += chk.strict_valid
                td_lenient += chk.lenient_valid
                td_action_ok += bool(chk.lenient_valid and acceptable)
                row.update(turn_decision={"strict_valid": chk.strict_valid, "lenient_valid": chk.lenient_valid,
                                          "action": chk.action, "action_acceptable": acceptable,
                                          "errors": chk.errors[:5]})
            res["items"].append(row)
            log(f"{p['prompt_id']}: TTFT {row['ttft_ms']:7.1f} ms  {row['tokens_per_s']:6.1f} tok/s"
                + (f"  turn-decision {'valid' if row['turn_decision']['strict_valid'] else 'INVALID'}"
                   if p["expects_turn_decision"] else ""))
    memory = mem.summary()
    res["environment"]["memory"] = memory

    add_metric(res, "prompts_total", len(prompts))
    add_metric(res, "prompts_failed", failed)
    if ttfts:
        add_metric(res, "ttft_median", round(median(ttfts), 1), "ms")
        add_metric(res, "ttft_p90", round(_percentile(ttfts, 0.9), 1), "ms")
        add_metric(res, "ttft_mean", round(mean(ttfts), 1), "ms")
    if tps:
        add_metric(res, "tokens_per_s_mean", round(mean(tps), 2), "tok/s")
        add_metric(res, "tokens_per_s_median", round(median(tps), 2), "tok/s")
    if td_total:
        add_metric(res, "turn_decision_valid_pct", round(100 * td_strict / td_total, 1), "%", n=td_total)
        add_metric(res, "turn_decision_valid_lenient_pct", round(100 * td_lenient / td_total, 1), "%", n=td_total)
        add_metric(res, "turn_decision_action_acceptable_pct", round(100 * td_action_ok / td_total, 1), "%", n=td_total)
    if "peak_used_mib" in memory:
        add_metric(res, "memory_peak_used", memory["peak_used_mib"], "MiB", method=memory.get("method"))
    res["notes"] = ("Measured by eval/benchmark/run.py. Arabic quality is scored separately and blind "
                    "(blind.py -> experts -> score.py).")
    return res


def default_out(model: str) -> Path:
    return ROOT / "eval" / "results" / f"benchmark-{slug(model)}-{datetime.now(timezone.utc):%Y%m%d-%H%M}.json"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", required=True, help="OpenAI-compatible base URL ending in /v1")
    ap.add_argument("--model", required=True, help="model ID exactly as served (GET /v1/models)")
    ap.add_argument("--prompts", type=Path, default=PROMPTS_PATH)
    ap.add_argument("--out", type=Path, help="results file (default eval/results/benchmark-<model>-<time>.json)")
    ap.add_argument("--temperature", type=float, default=0.2)
    ap.add_argument("--max-tokens", type=int, default=400)
    ap.add_argument("--top-p", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=2027)
    ap.add_argument("--extra-body", default="{}", help='JSON merged into every request, e.g. chat_template_kwargs')
    ap.add_argument("--memory", choices=["auto", "nvidia-smi", "meminfo", "none"], default="auto")
    ap.add_argument("--host-label", help="where this runs, e.g. spark-1 (results must come from Spark 1)")
    ap.add_argument("--run-label", help="schedule slot, e.g. run-1 (NOT the blind label)")
    ap.add_argument("--timeout", type=float, default=180)
    ap.add_argument("--limit", type=int, help="only the first N prompts (rehearsal)")
    ap.add_argument("--warmup", type=int, default=1)
    a = ap.parse_args(argv)
    try:
        extra = json.loads(a.extra_body)
        if not isinstance(extra, dict):
            raise ValueError("must be a JSON object")
    except ValueError as e:
        print(f"error: --extra-body is not a JSON object: {e}", file=sys.stderr)
        return 2
    try:
        res = run_benchmark(a.base_url, a.model, prompts_path=a.prompts, temperature=a.temperature,
                            max_tokens=a.max_tokens, top_p=a.top_p, seed=a.seed, extra_body=extra,
                            memory_method=a.memory, host_label=a.host_label, run_label=a.run_label,
                            api_key=os.environ.get("VLLM_API_KEY"), timeout=a.timeout, limit=a.limit,
                            warmup=a.warmup)
    except BenchmarkError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    out = write_results(res, a.out or default_out(a.model))
    print("\n" + "\n".join(f"  {m['name']:<38} {m['value']} {m.get('unit', '')}" for m in res["metrics"]))
    print(f"\nresults written to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
