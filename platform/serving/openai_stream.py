"""Minimal streaming client for an OpenAI-compatible server (vLLM). Measures time to
first token (TTFT) and output tokens per second. Only needs `requests`."""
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

    @property
    def tokens_per_s(self) -> float:
        gen_time = self.total_s - self.ttft_s
        return (self.completion_tokens - 1) / gen_time if gen_time > 0 and self.completion_tokens > 1 else 0.0


def stream_chat(base_url: str, model: str, messages: list[dict], max_tokens: int = 256,
                temperature: float = 0.2, api_key: str | None = None, timeout: float = 120) -> StreamResult:
    """base_url like http://10.0.0.11:8000/v1"""
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    body = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature,
            "stream": True, "stream_options": {"include_usage": True}}
    t0 = time.perf_counter()
    ttft = None
    parts: list[str] = []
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
            for ch in obj.get("choices", []):
                piece = (ch.get("delta") or {}).get("content")
                if piece:
                    if ttft is None:
                        ttft = time.perf_counter() - t0
                    parts.append(piece)
                    chunks += 1
    total = time.perf_counter() - t0
    return StreamResult(text="".join(parts), ttft_s=ttft if ttft is not None else total, total_s=total,
                        completion_tokens=usage.get("completion_tokens", chunks),
                        prompt_tokens=usage.get("prompt_tokens"), chunks=chunks)
