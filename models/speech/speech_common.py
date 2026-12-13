"""Shared rules for the speech test set (Student 2, Week 2).

One place for the naming convention, the metadata columns and their allowed values,
so that the recorder (record_session.py), the checker (check_recordings.py) and the
uploader (upload_minio.py) can never disagree.

Naming (Week 2 guide, slide 10):  spk-007_t03.wav  ->  speaker spk-007, turn t03.
Pseudonyms only: no personal names anywhere in file names, metadata or logs.
"""
from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT_PATH = Path(__file__).resolve().parent / "recording-script-v0.json"

SPEAKER_RE = re.compile(r"^spk-(\d{3})$")
FILE_RE = re.compile(r"^spk-(\d{3})_t(\d{2})\.wav$")
SESSION_RE = re.compile(r"^RS-\d{8}-\d{3}-\d{2}$")          # RS-20270112-007-01
CONSENT_RE = re.compile(r"^CONSENT-\d{4}-\d{4}$")           # CONSENT-2027-0012 (docs/consent-form.md)
OPERATOR_RE = re.compile(r"^OP-\d{1,2}$")                   # recording operator pseudonym
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ITEM_RE = re.compile(r"^[A-Z]{2,6}[0-9]{0,4}-LO[0-9]{2}-B[1-6]-[0-9]{4}$")

RECORDING_FORMAT = {"sample_rate": 16000, "channels": 1, "sample_width_bytes": 2}
REHEARSAL_SPEAKER = "spk-000"   # reserved: operator rehearsal, never a participant

# Metadata columns (on-site metadata.csv, never in Git). Allowed values are deliberately coarse:
# only what the protocol needs to balance the test set (gender, age band, dialect region).
ALLOWED = {
    "style": {"read", "spontaneous", "free"},
    "room": {"quiet", "realistic"},
    "microphone": {"headset", "laptop"},
    "dialect": {"cairo", "delta", "upper_egypt", "other"},
    "age_band": {"18-24", "25-34", "35-49", "50+", "undisclosed"},
    "gender": {"F", "M", "undisclosed"},
    "validation_status": {"PASS", "WARN", "FAIL", "NOT_CHECKED"},
    "recording_status": {"recorded", "skipped", "rehearsal"},
    "rerecord_required": {"yes", "no"},
}
METADATA_COLUMNS = [
    "file", "speaker_id", "session_id", "recording_date", "session_no", "turn", "item_id", "style",
    "room", "microphone", "dialect", "age_band", "gender", "consent_ref", "duration_s",
    "validation_status", "recording_status", "rerecord_required", "operator", "notes", "reference",
]
REQUIRED_COLUMNS = [c for c in METADATA_COLUMNS if c not in {"item_id", "notes", "reference"}]


def parse_filename(name: str) -> tuple[str, str] | None:
    """'spk-007_t03.wav' -> ('spk-007', 't03'); None if the name breaks the convention."""
    m = FILE_RE.match(name)
    if not m:
        return None
    return f"spk-{m.group(1)}", f"t{m.group(2)}"


def wav_name(speaker_id: str, turn: str) -> str:
    if not SPEAKER_RE.match(speaker_id):
        raise ValueError(f"speaker id {speaker_id!r} must look like spk-007")
    if not re.match(r"^t\d{2}$", turn):
        raise ValueError(f"turn {turn!r} must look like t03")
    return f"{speaker_id}_{turn}.wav"


def validate_metadata_row(row: dict) -> list[str]:
    """Return a list of problems with one metadata row (empty list = valid)."""
    errs = []
    for c in REQUIRED_COLUMNS:
        if not str(row.get(c, "") or "").strip():
            errs.append(f"missing value: {c}")
    for c, allowed in ALLOWED.items():
        v = str(row.get(c, "") or "").strip()
        if v and v not in allowed:
            errs.append(f"invalid {c} {v!r} (allowed: {', '.join(sorted(allowed))})")
    checks = [("speaker_id", SPEAKER_RE), ("session_id", SESSION_RE), ("consent_ref", CONSENT_RE),
              ("operator", OPERATOR_RE), ("recording_date", DATE_RE)]
    for c, rx in checks:
        v = str(row.get(c, "") or "").strip()
        if v and not rx.match(v):
            errs.append(f"invalid {c} {v!r}")
    item = str(row.get("item_id", "") or "").strip()
    if item and not ITEM_RE.match(item):
        errs.append(f"invalid item_id {item!r}")
    f = str(row.get("file", "") or "").strip()
    if f:
        parsed = parse_filename(Path(f).name)
        if parsed is None:
            errs.append(f"file name {Path(f).name!r} breaks the convention spk-007_t03.wav")
        else:
            spk, turn = parsed
            if row.get("speaker_id") and row["speaker_id"] != spk:
                errs.append(f"speaker_id {row['speaker_id']} does not match file {Path(f).name}")
            if row.get("turn") and row["turn"] != turn:
                errs.append(f"turn {row['turn']} does not match file {Path(f).name}")
    sn = str(row.get("session_no", "") or "").strip()
    if sn and not sn.isdigit():
        errs.append(f"invalid session_no {sn!r}")
    d = str(row.get("duration_s", "") or "").strip()
    if d:
        try:
            if float(d) < 0:
                errs.append("duration_s is negative")
        except ValueError:
            errs.append(f"invalid duration_s {d!r}")
    if row.get("speaker_id") == REHEARSAL_SPEAKER and row.get("recording_status") != "rehearsal":
        errs.append("spk-000 is reserved for operator rehearsals (recording_status must be 'rehearsal')")
    return errs


def read_metadata(path: Path) -> list[dict]:
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"{path}: metadata.csv is missing columns: {', '.join(missing)}")
        return list(reader)


def append_metadata(path: Path, rows: list[dict]) -> None:
    path = Path(path)
    new = not path.exists() or path.stat().st_size == 0
    with path.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=METADATA_COLUMNS, extrasaction="ignore")
        if new:
            w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in METADATA_COLUMNS})


@dataclass
class ScriptTurn:
    turn: str
    style: str
    prompt_ar: str
    prompt_en: str = ""
    item_id: str | None = None
    source: str = ""
    target_s: int = 30


@dataclass
class RecordingScript:
    script_id: str
    version: str
    status: str
    turns: list[ScriptTurn] = field(default_factory=list)

    @property
    def turn_ids(self) -> list[str]:
        return [t.turn for t in self.turns]

    @property
    def target_total_s(self) -> int:
        return sum(t.target_s for t in self.turns)


def load_script(path: Path = SCRIPT_PATH) -> RecordingScript:
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    turns = [ScriptTurn(**{k: t.get(k) for k in ScriptTurn.__dataclass_fields__ if k in t}) for t in doc["turns"]]
    return RecordingScript(doc["script_id"], doc["version"], doc["status"], turns)


def inside_git_repo(path: Path) -> bool:
    """True when `path` is inside a Git working tree (recordings must never land there)."""
    p = Path(path).resolve()
    for parent in [p, *p.parents]:
        if (parent / ".git").exists():
            return True
    return False


def utf8_console() -> None:
    """Windows consoles may use a legacy code page that cannot print Arabic: switch stdout/stderr to UTF-8."""
    import sys

    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
