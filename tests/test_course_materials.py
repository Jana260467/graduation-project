"""course_materials/ (Student 1, Week 2): generated from the course files, never edited by hand; every
question-bank item quotes its lecture section word for word."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "models" / "qgen"))
import course  # noqa: E402


def test_generated_course_material_files_are_up_to_date():
    r = subprocess.run([sys.executable, str(ROOT / "course_materials/build_lo_mapping.py"), "--check"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_learning_objectives_extracted_from_syllabus():
    lo = json.loads((ROOT / "course_materials/03_learning_objectives/learning_objectives.json").read_text(encoding="utf-8"))
    ids = [o["outcome_id"] for o in lo["learning_objectives"]]
    assert ids == [f"LO0{i}" for i in range(1, 8)]
    syllabus = (ROOT / "course/AI201/syllabus.md").read_text(encoding="utf-8")
    for o in lo["learning_objectives"]:
        assert o["text"] in syllabus and (ROOT / o["lecture_file"]).is_file()


@pytest.mark.parametrize("item", course.load_bank(), ids=lambda b: b["item_id"])
def test_bank_item_quotes_its_section_verbatim(item):
    sp = item["source_passage"]
    doc = "course/AI201/lectures/" + sp["document"].split("lectures/")[-1]
    assert course.quote_in_section(doc, sp["location"], sp["text"]), f"{item['item_id']}: {sp['location']}"


def test_mapping_covers_every_objective_with_material_and_questions():
    m = json.loads((ROOT / "course_materials/04_lo_mapping/lo_mapping.json").read_text(encoding="utf-8"))
    for lo in m["learning_objectives"]:
        assert lo["course_material"]["sections"], lo["outcome_id"]
        assert lo["question_bank_items"] and lo["benchmark_prompts"], lo["outcome_id"]
        assert all(i["quote_verbatim"] for i in lo["question_bank_items"])
