"""Count recording sessions and hand transcripts for the Week 3 evidence. Prints totals only, no speaker details.

    python models/speech/speech_evidence.py --metadata <on-site folder>/metadata.csv
    python models/speech/speech_evidence.py --metadata <...>/metadata.csv --transcripts <on-site folder>/transcripts.csv

transcripts.csv stays on site next to the recordings, never in Git. Columns (example: docs/week3/transcripts.example.csv):
speaker_id, turn, text, transcriber, checked_by [, second_text]
`transcriber` and `checked_by` are codes (TR-1, TR-2) and must be two different people. `second_text` is an independent
second transcript, used to measure how far two people agree.

A session counts as FULL only when every script turn is recorded, no turn is FAIL or unchecked, and the consent
reference is valid. It counts as TRANSCRIBED or CHECKED only when that is true for all its turns.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "eval")]
from harness.metrics import wer  # noqa: E402
from harness.text_norm import drop_unclear_marks, normalize_arabic  # noqa: E402
from speech_common import (  # noqa: E402
    CONSENT_RE, REHEARSAL_SPEAKER, inside_git_repo, load_script, read_metadata, utf8_console,
)

TRANSCRIBER_RE = re.compile(r"^TR-\d{1,2}$")
COLUMNS = {"speaker_id", "turn", "text", "transcriber", "checked_by"}
TARGET_SPEAKERS, TARGET_TRANSCRIBED = 30, 10
RANK = {"PASS": 0, "WARN": 1, "NOT_CHECKED": 2, "FAIL": 3}


def read_transcripts(path: Path) -> dict[tuple[str, str], dict]:
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"transcripts file is missing columns: {', '.join(sorted(missing))}")
        out = {}
        for n, r in enumerate(reader, 2):
            key = (r["speaker_id"], r["turn"])
            if key in out:
                raise ValueError(f"transcripts line {n}: this speaker and turn appear twice")
            for c in ("transcriber", "checked_by"):
                if r[c] and not TRANSCRIBER_RE.match(r[c]):
                    raise ValueError(f"transcripts line {n}: {c} must be a code like TR-1, never a name")
            if r["checked_by"] and r["checked_by"] == r["transcriber"]:
                raise ValueError(f"transcripts line {n}: the checker must be a different person")
            out[key] = r
        return out


def summarise(rows: list[dict], script_turns: list[str], transcripts: dict | None = None) -> dict:
    transcripts = transcripts or {}
    best: dict[str, dict[str, dict]] = {}  # speaker -> turn -> best take (a re-record replaces a failed turn)
    for r in rows:
        if r["recording_status"] != "recorded" or r["speaker_id"] == REHEARSAL_SPEAKER:
            continue
        takes = best.setdefault(r["speaker_id"], {})
        old = takes.get(r["turn"])
        if old is None or RANK.get(r["validation_status"], 2) <= RANK.get(old["validation_status"], 2):
            takes[r["turn"]] = r
    full, transcribed, checked, refs, seconds = [], 0, 0, [], []
    counts = dict.fromkeys(RANK, 0)
    for spk, takes in best.items():
        for r in takes.values():
            counts[r["validation_status"] if r["validation_status"] in RANK else "NOT_CHECKED"] += 1
        consent = {r["consent_ref"] for r in takes.values()}
        ok = (set(script_turns) <= set(takes) and len(consent) == 1 and CONSENT_RE.match(next(iter(consent)))
              and all(r["validation_status"] in {"PASS", "WARN"} for r in takes.values()))
        mine = [transcripts.get((spk, t), {}) for t in script_turns]
        if ok:
            full.append(spk)
            has_text = all((m.get("text") or "").strip() and m.get("transcriber") for m in mine)
            transcribed += has_text
            checked += has_text and all(m.get("checked_by") for m in mine)
        for t in takes:
            m = transcripts.get((spk, t), {})
            if (m.get("second_text") or "").strip() and normalize_arabic(drop_unclear_marks(m.get("text") or "")):
                refs.append(drop_unclear_marks(m["text"]))
                seconds.append(drop_unclear_marks(m["second_text"]))
    return {"full_sessions": len(full), "partial_sessions": len(best) - len(full), "turns": counts,
            "minutes": round(sum(float(r["duration_s"]) for t in best.values() for r in t.values()) / 60, 1),
            "sessions_transcribed": transcribed, "sessions_checked": checked,
            "double_transcribed_turns": len(refs),
            "transcriber_difference": round(wer(refs, seconds), 4) if refs else None}


def markdown(s: dict) -> str:
    t = s["turns"]
    diff = "not measured" if s["transcriber_difference"] is None else f"{s['transcriber_difference']:.1%}"
    return "\n".join([
        "| Count | Achieved | Target |", "|---|---|---|",
        f"| Full consented sessions | {s['full_sessions']} | {TARGET_SPEAKERS} |",
        f"| Partial sessions (not counted) | {s['partial_sessions']} | |",
        f"| Full sessions transcribed by hand | {s['sessions_transcribed']} | {TARGET_TRANSCRIBED} |",
        f"| Full sessions checked by a second person | {s['sessions_checked']} | {TARGET_TRANSCRIBED} |",
        f"| Turns PASS / WARN / FAIL / not checked | {t['PASS']} / {t['WARN']} / {t['FAIL']} / {t['NOT_CHECKED']} | |",
        f"| Minutes recorded | {s['minutes']} | |",
        f"| Word difference between two transcribers | {diff} ({s['double_transcribed_turns']} turns) | |"])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--metadata", type=Path, required=True)
    ap.add_argument("--transcripts", type=Path)
    a = ap.parse_args(argv)
    for p in (a.metadata, a.transcripts):
        if p and inside_git_repo(p.parent):
            print("REFUSED: recording data and transcripts must stay outside the Git repository", file=sys.stderr)
            return 2
    try:
        s = summarise(read_metadata(a.metadata), load_script().turn_ids,
                      read_transcripts(a.transcripts) if a.transcripts else None)
    except (OSError, ValueError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(markdown(s))
    return 0


if __name__ == "__main__":
    utf8_console()
    raise SystemExit(main())
