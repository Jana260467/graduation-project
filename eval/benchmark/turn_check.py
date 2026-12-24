"""Turn-decision compliance: is a model's raw answer a valid turn decision (contract #1)?

Measured WITHOUT guided decoding (plan, fairness rule 4): the model gets the format only in its system
prompt, and we check what it actually wrote.

* strict  - the whole answer (after trimming whitespace) is one JSON object. This is the headline number,
            because the voice agent reads the answer as-is.
* lenient - a single ```json fenced block or the first {...} object in the text. Reported separately so we
            can tell "can't follow the format" from "adds a fence".

The model only writes the decision fields (action, item_id, bloom_level, utterance, language, reason,
evidence_turn_indexes). The runtime always knows the envelope (contract, version, session_id, turn_index,
decided_at, model, time_remaining_s, questions_asked_so_far), so we add it before validating the whole object
against contracts/turn_decision.v0.schema.json. Any other key the model invents makes the decision invalid.
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "contracts"))
from validate import errors_for  # noqa: E402

SCHEMA = json.loads((ROOT / "contracts" / "turn_decision.v0.schema.json").read_text(encoding="utf-8"))
CONTRACT_VERSION = SCHEMA["properties"]["version"]["const"]
ENVELOPE_KEYS = {"contract", "version", "session_id", "turn_index", "decided_at", "model",
                 "time_remaining_s", "questions_asked_so_far"}
BENCH_SESSION_ID = "SES-20270111-BENCH0"
_FENCE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.S)
_THINK = re.compile(r"<think>.*?</think>", re.S)


@dataclass
class TurnCheck:
    strict_valid: bool
    lenient_valid: bool
    parsed: dict | None
    errors: list[str] = field(default_factory=list)
    action: str | None = None


def _first_object(text: str) -> str | None:
    """The first {...} in text that parses as JSON, or None."""
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            obj, end = dec.raw_decode(text, m.start())
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            return text[m.start():end]
    return None


def wrap(decision: dict, prompt: dict, model_id: str, prompt_version: str, latency_ms: int | None) -> dict:
    """Add the runtime envelope to the model-written fields (envelope values always win)."""
    st = prompt.get("session_state") or {}
    model = {"model_id": model_id, "endpoint": "interviewer-llm", "prompt_version": prompt_version}
    if latency_ms is not None:
        model["latency_ms"] = max(0, int(latency_ms))
    env = {"contract": "turn_decision", "version": CONTRACT_VERSION, "session_id": BENCH_SESSION_ID,
           "turn_index": st.get("turn_index", 0), "decided_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "model": model}
    for k in ("time_remaining_s", "questions_asked_so_far"):
        if k in st:
            env[k] = st[k]
    return {**decision, **env}


def _validate(obj, prompt, model_id, prompt_version, latency_ms) -> tuple[list[str], list[str]]:
    """(schema errors, warnings). Envelope fields written by the model are only a warning: the runtime
    overwrites them."""
    if not isinstance(obj, dict):
        return ["answer is JSON but not an object"], []
    errs = [f"model wrote envelope field '{k}' (ignored, runtime value used)" for k in obj if k in ENVELOPE_KEYS]
    full = wrap({k: v for k, v in obj.items() if k not in ENVELOPE_KEYS}, prompt, model_id, prompt_version, latency_ms)
    return errors_for(full, "turn_decision"), errs


def check_turn(text: str, prompt: dict, model_id: str, prompt_version: str, latency_ms: int | None = None) -> TurnCheck:
    """Check one raw answer. Never raises on bad model output."""
    raw = _THINK.sub("", text or "").strip()  # reasoning that leaked into content is not part of the decision
    strict_obj, errors = None, []
    try:
        strict_obj = json.loads(raw)
    except json.JSONDecodeError as e:
        errors.append(f"strict: not a single JSON value ({e.msg if hasattr(e, 'msg') else e})")
    strict_valid = False
    if strict_obj is not None:
        schema_errs, warn = _validate(strict_obj, prompt, model_id, prompt_version, latency_ms)
        strict_valid = not schema_errs
        errors += [f"strict: {e}" for e in schema_errs] + warn
    lenient_obj = strict_obj if strict_valid else None
    lenient_valid = strict_valid
    if not strict_valid:
        m = _FENCE.search(raw)
        candidate = m.group(1) if m else _first_object(raw)
        if candidate:
            try:
                lenient_obj = json.loads(candidate)
                schema_errs, _ = _validate(lenient_obj, prompt, model_id, prompt_version, latency_ms)
                lenient_valid = not schema_errs
                errors += [f"lenient: {e}" for e in schema_errs]
            except json.JSONDecodeError as e:
                errors.append(f"lenient: extracted text is not JSON ({e.msg})")
        else:
            errors.append("lenient: no JSON object found")
    parsed = strict_obj if strict_valid else lenient_obj
    action = parsed.get("action") if isinstance(parsed, dict) else None
    return TurnCheck(strict_valid, lenient_valid, parsed if isinstance(parsed, dict) else None, errors, action)
