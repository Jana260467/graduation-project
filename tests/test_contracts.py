"""Every contract example must validate; common mistakes must be rejected."""
import copy
import json
from pathlib import Path

import pytest

from validate import CONTRACTS, EXAMPLES_DIR, errors_for, main

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((EXAMPLES_DIR / f"{name}.v0.example.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("name", sorted(CONTRACTS))
def test_example_is_valid(name):
    assert errors_for(load(name)) == []


def test_six_contracts_have_schema_and_example():
    assert len(CONTRACTS) == 6
    for name, schema in CONTRACTS.items():
        assert (ROOT / "contracts" / schema).exists()
        assert (EXAMPLES_DIR / f"{name}.v0.example.json").exists()


def test_cli_returns_zero():
    assert main([]) == 0


def test_bad_item_id_rejected():
    doc = load("question_item")
    doc["item_id"] = "ai201-q7"
    assert any("item_id" in e for e in errors_for(doc))


def test_unknown_turn_action_rejected():
    doc = load("turn_decision")
    doc["action"] = "ask_three_questions"
    assert errors_for(doc)


def test_grade_confidence_range():
    doc = load("grade_record")
    doc["confidence"] = 1.5
    assert errors_for(doc)


def test_session_record_requires_pseudonymous_student_ref():
    doc = load("session_record")
    doc["student_ref"] = "Ahmed Mohamed 20231234"
    assert any("student_ref" in e for e in errors_for(doc))


def test_harness_input_checks_embedded_session():
    doc = copy.deepcopy(load("eval_harness_input"))
    del doc["session"]["turns"]
    assert any("turns" in e for e in errors_for(doc))


def test_endpoint_needs_limits():
    doc = load("model_endpoints")
    del doc["services"][0]["limits"]
    assert errors_for(doc)
