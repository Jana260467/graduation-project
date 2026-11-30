"""Harness results format: shared by the eval harness, the Arabic check and the serving numbers."""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator

SCHEMA_PATH = Path(__file__).with_name("results.v0.schema.json")


def new_results(component: str, subject: dict, environment: dict | None = None) -> dict:
    return {
        "format": "harness_results",
        "version": "0.1.0",
        "run_id": f"RUN-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}-{uuid.uuid4().hex[:6]}",
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "component": component,
        "subject": subject,
        "environment": environment or {},
        "metrics": [],
        "items": [],
    }


def add_metric(results: dict, name: str, value, unit: str = "", **extra) -> None:
    results["metrics"].append({"name": name, "value": value, "unit": unit, **extra})


def validate_results(results: dict) -> None:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    errors = sorted(Draft202012Validator(schema).iter_errors(results), key=lambda e: list(e.path))
    if errors:
        raise ValueError("; ".join(e.message for e in errors))


def write_results(results: dict, path: Path) -> Path:
    validate_results(results)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path
