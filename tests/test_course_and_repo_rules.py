import json
import subprocess
from collections import Counter
from pathlib import Path

from validate import errors_for

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "course" / "AI201" / "question_bank"
AUDIO = {".wav", ".mp3", ".m4a", ".flac", ".ogg", ".webm"}


def test_question_bank_items_valid_and_balanced():
    files = sorted(BANK.glob("*.json"))
    assert len(files) == 21
    per_lo = Counter()
    for f in files:
        doc = json.loads(f.read_text(encoding="utf-8"))
        assert errors_for(doc) == [], f.name
        assert f.stem == doc["item_id"]
        assert doc["item_id"].split("-")[2] == f"B{doc['bloom_level']['level']}"
        assert abs(sum(p["weight"] for p in doc["expected_answer_points"]) - 1) < 1e-9
        per_lo[doc["outcome"]["outcome_id"]] += 1
    assert per_lo == Counter({f"LO0{i}": 3 for i in range(1, 8)})


def test_rubric_weights_sum_to_one():
    rubric = json.loads((ROOT / "course/AI201/rubric.json").read_text(encoding="utf-8"))
    assert abs(sum(c["weight"] for c in rubric["criteria"]) - 1) < 1e-9


def _tracked_files():
    try:
        out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
        return [Path(x) for x in out.splitlines()]
    except (OSError, subprocess.CalledProcessError):  # not a git checkout (e.g. a zip): scan files
        return [p.relative_to(ROOT) for p in ROOT.rglob("*") if ".git" not in p.parts and ".local-clips" not in p.parts]


def test_no_audio_in_repository():
    """Week 1 rule: audio and personal data never go into Git."""
    assert [p for p in _tracked_files() if p.suffix.lower() in AUDIO] == []


def test_gitignore_blocks_audio():
    rules = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for ext in ("*.wav", "*.mp3", ".env"):
        assert ext in rules
