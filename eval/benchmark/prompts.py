"""Load, check and render the 30 AI201 benchmark prompts (eval/benchmark/prompts-30.jsonl).

Every prompt is one interviewer turn grounded in a quoted passage of the AI201 lecture notes. The same
system prompt and the same rendering are used for every candidate model (fairness rules 1-2 of the plan).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROMPTS_PATH = HERE / "prompts-30.jsonl"
SYSTEM_PROMPTS_PATH = HERE / "system-prompts-v0.json"
TURN_DECISION_SCHEMA = ROOT / "contracts" / "turn_decision.v0.schema.json"
BANK_DIR = ROOT / "course" / "AI201" / "question_bank"

REQUIRED = {"prompt_id", "outcome_id", "unit", "variety", "turn_type", "expects_turn_decision", "item_id",
            "bloom_level", "source", "student_turn", "instruction"}
VARIETIES = {"msa", "ar-EG"}
TURN_TYPES = {"ask", "follow_up", "repeat", "encourage", "close", "student_question"}


def normalise_source_text(text: str) -> str:
    """Lecture markdown -> plain text for quote checks: drop bold markers, blockquote '>' and escapes,
    collapse whitespace. Single '*' is kept because it is meaningful (h*(n), A*)."""
    text = text.replace("**", "").replace("\\*", "*")
    text = re.sub(r"(?m)^\s*>\s?", "", text)
    return re.sub(r"\s+", " ", text)


def load_prompts(path: Path = PROMPTS_PATH) -> list[dict]:
    rows = []
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError(f"{path}:{n}: not valid JSON ({e})") from e
    return rows


def check_prompt(p: dict) -> list[str]:
    """Problems with one prompt record (empty list = fine). Used by the tests and by run.py before a run."""
    errs = []
    missing = REQUIRED - p.keys()
    if missing:
        return [f"{p.get('prompt_id', '?')}: missing {sorted(missing)}"]
    pid = p["prompt_id"]
    if not re.fullmatch(r"BM[0-9]{2}", pid):
        errs.append(f"{pid}: prompt_id must look like BM01")
    if not re.fullmatch(r"LO0[1-7]", p["outcome_id"]):
        errs.append(f"{pid}: outcome_id must be LO01..LO07")
    if p["variety"] not in VARIETIES:
        errs.append(f"{pid}: variety must be one of {sorted(VARIETIES)}")
    if p["turn_type"] not in TURN_TYPES:
        errs.append(f"{pid}: unknown turn_type {p['turn_type']}")
    if not isinstance(p["bloom_level"], int) or not 1 <= p["bloom_level"] <= 6:
        errs.append(f"{pid}: bloom_level must be 1..6")
    src = p["source"]
    doc = ROOT / src.get("document", "")
    if not doc.is_file():
        errs.append(f"{pid}: source document {src.get('document')} not found")
    else:
        body = normalise_source_text(doc.read_text(encoding="utf-8"))
        if normalise_source_text(src.get("quote", "")) not in body:
            errs.append(f"{pid}: quote not found verbatim in {src['document']}")
        heading = src.get("location", "").lstrip("§ ")  # "§1.2 Agents" cites the heading "## 1.2 Agents"
        if not heading or f"# {heading}" not in body:
            errs.append(f"{pid}: location '{heading}' is not a heading of {src['document']}")
    if p["item_id"] is not None:
        item_file = BANK_DIR / f"{p['item_id']}.json"
        if not item_file.is_file():
            errs.append(f"{pid}: item {p['item_id']} not in the question bank")
        else:
            item = json.loads(item_file.read_text(encoding="utf-8"))
            if item["outcome"]["outcome_id"] != p["outcome_id"] or item["bloom_level"]["level"] != p["bloom_level"]:
                errs.append(f"{pid}: outcome/bloom differ from item {p['item_id']}")
    if p["expects_turn_decision"]:
        if not p.get("acceptable_actions"):
            errs.append(f"{pid}: turn-decision prompt needs acceptable_actions")
        st = p.get("session_state") or {}
        if not {"turn_index", "time_remaining_s", "questions_asked_so_far"} <= st.keys():
            errs.append(f"{pid}: turn-decision prompt needs session_state")
    return errs


def _item_question(item_id: str | None) -> str | None:
    if not item_id:
        return None
    return json.loads((BANK_DIR / f"{item_id}.json").read_text(encoding="utf-8"))["question"]["ar"]


def system_prompts() -> dict:
    """The versioned system prompts, with the contract's action and language lists filled in."""
    sp = json.loads(SYSTEM_PROMPTS_PATH.read_text(encoding="utf-8"))
    schema = json.loads(TURN_DECISION_SCHEMA.read_text(encoding="utf-8"))["properties"]
    actions = ", ".join(f'"{a}"' for a in schema["action"]["enum"])
    langs = ", ".join(f'"{x}"' for x in schema["language"]["enum"])
    sp["turn_decision"] = sp["turn_decision"].replace("{actions}", actions).replace("{languages}", langs)
    return sp


def render_user(p: dict) -> str:
    """The user message: quoted course passage, the bank question (if any), the student's last turn, the task."""
    src = p["source"]
    lines = [f"المادة المرجعية (AI201، {src['location']}): «{src['quote']}»"]
    q = _item_question(p["item_id"])
    if q:
        lines.append(f"سؤال البند ({p['item_id']}، مستوى بلوم {p['bloom_level']}): {q}")
    else:
        lines.append(f"مستوى بلوم المستهدف: {p['bloom_level']}")
    if p.get("session_state"):
        st = p["session_state"]
        lines.append(f"حالة الجلسة: الدور رقم {st['turn_index']}، الوقت المتبقي {st['time_remaining_s']} ثانية، "
                     f"عدد الأسئلة حتى الآن {st['questions_asked_so_far']}.")
    if p.get("student_turn"):
        lines.append(f"قال الطالب: «{p['student_turn']}»")
    lines.append(f"المطلوب: {p['instruction']}")
    return "\n".join(lines)


def build_messages(p: dict, sp: dict | None = None) -> list[dict]:
    sp = sp or system_prompts()
    system = sp["turn_decision"] if p["expects_turn_decision"] else sp["free_text"]
    return [{"role": "system", "content": system}, {"role": "user", "content": render_user(p)}]
