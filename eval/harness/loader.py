"""Load session exports: one contract #6 JSON file per session."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO = Path(__file__).resolve().parents[2]
if str(_REPO / "contracts") not in sys.path:
    sys.path.insert(0, str(_REPO / "contracts"))

from validate import errors_for  # noqa: E402  (contracts/validate.py)


class ExportError(ValueError):
    pass


def load_export(path: Path) -> dict:
    with Path(path).open(encoding="utf-8") as f:
        doc = json.load(f)
    errs = errors_for(doc, "eval_harness_input")
    if errs:
        raise ExportError(f"{path}: " + "; ".join(errs))
    return doc


def load_exports(directory: Path) -> list[dict]:
    files = sorted(Path(directory).glob("*.json"))
    if not files:
        raise ExportError(f"no *.json session exports in {directory}")
    return [load_export(p) for p in files]
