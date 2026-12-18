"""Read the AI201 course package (course/AI201/) into Python: learning outcomes, lecture units and their
sections, and blueprint cells (outcome x Bloom level).

Everything is parsed from the real files - nothing is typed in here - so the generator, the benchmark and
course_materials/ all agree with the syllabus. Used by models/qgen/generate.py and
course_materials/build_lo_mapping.py.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COURSE_DIR = ROOT / "course" / "AI201"
SYLLABUS = COURSE_DIR / "syllabus.md"
LECTURES = COURSE_DIR / "lectures"
BANK = COURSE_DIR / "question_bank"
RUBRIC = COURSE_DIR / "rubric.json"

BLOOM_NAMES = {1: "remember", 2: "understand", 3: "apply", 4: "analyze", 5: "evaluate", 6: "create"}


@dataclass
class Outcome:
    outcome_id: str
    text: str
    highest_bloom: int
    unit: int


@dataclass
class Section:
    heading: str          # e.g. "3.4 Designing heuristics (8-puzzle)" or "Key points"
    text: str

    @property
    def location(self) -> str:
        return f"§{self.heading}" if re.match(r"\d", self.heading) else self.heading


@dataclass
class Unit:
    unit: int
    title: str            # H1 of the lecture file
    path: Path
    reading: str          # AIMA chapters from the "Reading:" line
    sections: list[Section] = field(default_factory=list)

    @property
    def document(self) -> str:
        return self.path.relative_to(ROOT).as_posix()


def course_id() -> str:
    return "AI201"


def load_outcomes(path: Path = SYLLABUS) -> list[Outcome]:
    """Parse the 'Learning outcomes' table of syllabus.md:  | LO01 | text | 2 Understand | 1 |"""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(LO\d{2})\s*\|\s*(.+?)\s*\|\s*(\d)\s+\w+\s*\|\s*(\d+)\s*\|\s*$", line)
        if m:
            rows.append(Outcome(m.group(1), m.group(2), int(m.group(3)), int(m.group(4))))
    if not rows:
        raise ValueError(f"no learning-outcome rows found in {path}")
    return rows


def load_units(lectures: Path = LECTURES) -> dict[int, Unit]:
    units = {}
    for f in sorted(lectures.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        h1 = re.search(r"^# (Unit (\d+).*)$", text, re.M)
        if not h1:
            continue
        reading = re.search(r"\*\*Reading:\*\*\s*([^·\n]+)", text)
        u = Unit(int(h1.group(2)), h1.group(1).strip(), f, reading.group(1).strip() if reading else "")
        parts = re.split(r"^## (.+)$", text, flags=re.M)
        for heading, body in zip(parts[1::2], parts[2::2]):
            u.sections.append(Section(heading.strip(), body.strip()))
        units[u.unit] = u
    return units


def cell_id(outcome_id: str, bloom: int, course: str = "AI201") -> str:
    return f"{course}-{outcome_id}-B{bloom}"


def blueprint_cells() -> list[dict]:
    """Every cell the syllabus allows: each outcome at Bloom levels 1 .. its highest level.
    How many items each cell needs is decided in the Week 3 blueprint grid (count: null until then)."""
    units = load_units()
    cells = []
    for o in load_outcomes():
        u = units[o.unit]
        for b in range(1, o.highest_bloom + 1):
            cells.append({"cell_id": cell_id(o.outcome_id, b), "outcome_id": o.outcome_id, "outcome_text": o.text,
                          "bloom_level": b, "bloom_name": BLOOM_NAMES[b], "topic": u.title,
                          "source_document": u.document, "source_sections": [s.location for s in u.sections],
                          "aima_reading": u.reading, "count": None})
    return cells


def get_cell(cid: str) -> dict:
    for c in blueprint_cells():
        if c["cell_id"] == cid:
            return c
    raise KeyError(f"unknown blueprint cell {cid}; cells exist only up to each outcome's highest Bloom level "
                   f"in syllabus.md")


def load_bank() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(BANK.glob("*.json"))]


def normalise(text: str) -> str:
    """Markdown -> plain text for verbatim quote checks (same rule as eval/benchmark/prompts.py)."""
    text = text.replace("**", "").replace("\\*", "*")
    text = re.sub(r"(?m)^\s*>\s?", "", text)
    return re.sub(r"\s+", " ", text).strip()


def quote_in_section(document: str, location: str, quote: str) -> bool:
    """True if `quote` appears verbatim in the section `location` of `document`."""
    path = ROOT / document
    if not path.is_file():
        return False
    units = {u.path.resolve(): u for u in load_units().values()}
    u = units.get(path.resolve())
    if u is None:
        return normalise(quote) in normalise(path.read_text(encoding="utf-8"))
    want = location.lstrip("§ ").strip()
    for s in u.sections:
        if s.heading == want:
            return normalise(quote) in normalise(s.text)
    return False
