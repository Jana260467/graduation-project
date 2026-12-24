"""Minimal streaming client for an OpenAI-compatible server (vLLM). Measures time to
first token (TTFT) and output tokens per second. Only needs `requests`.

Week 2 (Student 1, interviewer benchmark): optional `extra_body` (e.g. chat_template_kwargs), and
reasoning tokens ("thinking" models such as Qwen3) are kept apart from the spoken text. `ttft_s` stays the
time to the first *content* token, i.e. what the candidate waits before the examiner starts speaking;
`ttft_any_s` is the time to the first token of any kind (content or reasoning)."""
from __future__ import annotations

import json
import time
from dataclasses import dataclass, field

import requests


@dataclass
class StreamResult:
    text: str
    ttft_s: float
    total_s: float
    completion_tokens: int
    prompt_tokens: int | None = None
    chunks: int = 0
    extra: dict = field(default_factory=dict)
    ttft_any_s: float | None = None        # first content OR reasoning token
    reasoning_text: str = ""               # delta.reasoning / delta.reasoning_content, never spoken
    finish_reason: str | None = None
    served_model: str | None = None        # "model" field echoed by the server

    @property
    def tokens_per_s(self) -> float:
        gen_time = self.total_s - self.ttft_s
        return (self.completion_tokens - 1) / gen_time if gen_time > 0 and self.completion_tokens > 1 else 0.0


def stream_chat(base_url: str, model: str, messages: list[dict], max_tokens: int = 256,
                temperature: float = 0.2, api_key: str | None = None, timeout: float = 120,
                extra_body: dict | None = None) -> StreamResult:
    """base_url like http://10.0.0.11:8000/v1. `extra_body` keys are merged into the request body
    (they cannot override model / messages / stream)."""
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature,
            "stream": True, "stream_options": {"include_usage": True}}
    for k, v in (extra_body or {}).items():
        if k in ("model", "messages", "stream"):
            raise ValueError(f"extra_body may not override '{k}'")
        body[k] = v
    t0 = time.perf_counter()
    ttft = None
    ttft_any = None
    parts: list[str] = []
    reasoning: list[str] = []
    finish = None
    served = None
    usage = {}
    chunks = 0
    with requests.post(f"{base_url.rstrip('/')}/chat/completions", json=body, headers=headers,
                       stream=True, timeout=timeout) as r:
        r.raise_for_status()
        for raw in r.iter_lines(decode_unicode=False):
            if not raw or not raw.startswith(b"data:"):
                continue
            data = raw[5:].strip()
            if data == b"[DONE]":
                break
            obj = json.loads(data)
            if obj.get("usage"):
                usage = obj["usage"]
            served = served or obj.get("model")
            for ch in obj.get("choices", []):
                delta = ch.get("delta") or {}
                finish = ch.get("finish_reason") or finish
                think = delta.get("reasoning") or delta.get("reasoning_content")
                if think:
                    if ttft_any is None:
                        ttft_any = time.perf_counter() - t0
                    reasoning.append(think)
                piece = delta.get("content")
                if piece:
                    now = time.perf_counter() - t0
                    if ttft is None:
                        ttft = now
                    if ttft_any is None:
                        ttft_any = now
                    parts.append(piece)
                    chunks += 1
    total = time.perf_counter() - t0
    return StreamResult(text="".join(parts), ttft_s=ttft if ttft is not None else total, total_s=total,
                        completion_tokens=usage.get("completion_tokens", chunks),
                        prompt_tokens=usage.get("prompt_tokens"), chunks=chunks,
                        ttft_any_s=ttft_any, reasoning_text="".join(reasoning), finish_reason=finish,
                        served_model=served)
