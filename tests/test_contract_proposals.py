"""Student 1's v0.2 contract proposals (docs/contracts/proposals/) are valid and complete."""
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "docs/contracts/proposals"
V0_TO_V02 = {"greet": ("ask", None), "ask_question": ("ask", None), "move_on": ("ask", None),
             "follow_up": ("follow_up", "probe"), "clarify": ("follow_up", "clarify"),
             "repeat": ("follow_up", "repeat"), "encourage": ("follow_up", "encourage"), "end_session": ("close", None)}


def _v(name):
    schema = json.loads((P / f"{name}.v0.2.proposal.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def _errors(v, doc):
    return [e.message for e in v.iter_errors(doc)]


def test_proposal_examples_validate():
    for name in ("turn_decision", "question_item"):
        ex = json.loads((P / f"{name}.v0.2.proposal.example.json").read_text(encoding="utf-8"))
        assert _errors(_v(name), ex) == [], name


def test_every_v0_action_maps_to_a_valid_v02_decision():
    v0 = json.loads((ROOT / "contracts/turn_decision.v0.schema.json").read_text(encoding="utf-8"))
    assert set(v0["properties"]["action"]["enum"]) == set(V0_TO_V02)
    v = _v("turn_decision")
    base = json.loads((P / "turn_decision.v0.2.proposal.example.json").read_text(encoding="utf-8"))
    for old, (action, kind) in V0_TO_V02.items():
        doc = {**base, "action": action, "follow_up_kind": kind}
        assert _errors(v, doc) == [], old


def test_follow_up_needs_a_kind_and_approval_needs_an_sme():
    td = json.loads((P / "turn_decision.v0.2.proposal.example.json").read_text(encoding="utf-8"))
    assert _errors(_v("turn_decision"), {**td, "follow_up_kind": None})
    qi = json.loads((P / "question_item.v0.2.proposal.example.json").read_text(encoding="utf-8"))
    assert _errors(_v("question_item"), {**qi, "status": "approved"})
