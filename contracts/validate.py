"""Validate every contract example (or any JSON file) against the v0 schemas.

Usage:
    python contracts/validate.py                 # check all examples in contracts/examples/
    python contracts/validate.py path/to/x.json  # check one file (contract is read from its "contract" field)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

CONTRACTS_DIR = Path(__file__).resolve().parent
EXAMPLES_DIR = CONTRACTS_DIR / "examples"

# contract name -> schema file. Numbers follow the Week 1 guide.
CONTRACTS = {
    "turn_decision": "turn_decision.v0.schema.json",          # 1
    "grade_record": "grade_record.v0.schema.json",            # 2
    "model_endpoints": "model_endpoints.v0.schema.json",      # 3
    "question_item": "question_item.v0.schema.json",          # 4
    "session_record": "session_record.v0.schema.json",        # 5
    "eval_harness_input": "eval_harness_input.v0.schema.json",  # 6
}


def _load(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def build_registry() -> Registry:
    resources = []
    for fname in CONTRACTS.values():
        schema = _load(CONTRACTS_DIR / fname)
        res = Resource.from_contents(schema)
        resources.append((schema["$id"], res))
        resources.append((fname, res))  # allow relative "$ref": "x.schema.json"
    return Registry().with_resources(resources)


_REGISTRY = None


def validator_for(contract: str) -> Draft202012Validator:
    global _REGISTRY
    if contract not in CONTRACTS:
        raise KeyError(f"Unknown contract '{contract}'. Known: {sorted(CONTRACTS)}")
    if _REGISTRY is None:
        _REGISTRY = build_registry()
    schema = _load(CONTRACTS_DIR / CONTRACTS[contract])
    return Draft202012Validator(schema, registry=_REGISTRY, format_checker=FormatChecker())


def errors_for(doc: dict, contract: str | None = None) -> list[str]:
    contract = contract or doc.get("contract")
    v = validator_for(contract)
    return [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}" for e in v.iter_errors(doc)]


def validate(doc: dict, contract: str | None = None) -> None:
    errs = errors_for(doc, contract)
    if errs:
        raise ValueError("; ".join(errs))


def main(argv: list[str]) -> int:
    files = [Path(a) for a in argv] or sorted(EXAMPLES_DIR.glob("*.json"))
    failed = 0
    for path in files:
        errs = errors_for(_load(path))
        if errs:
            failed += 1
            print(f"FAIL {path}")
            for e in errs:
                print(f"     {e}")
        else:
            print(f"OK   {path}")
    print(f"\n{len(files) - failed}/{len(files)} valid")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
