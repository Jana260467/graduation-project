"""Reference transcripts for the Week 1 carry-over clips (exit item 10: three Arabic clips, first WER).

The rehearsal clips are READ turns of the recording script, so the text the speaker read is a usable reference
for a first WER. (Hand transcripts, protocol section 8, replace it in Week 3 for the real test set.)

    python models/speech/week1_references.py --root D:/speech/week1 --turns t01 t03 t04
    python models/speech/smoke_test.py --clips D:/speech/week1/week1-wer --threads 2 --out eval/results/speech-smoke-week1.json

Writes <root>/week1-wer/metadata.csv (columns file, reference, speaker_id, turn) pointing at the recorded WAVs.
Only read turns are accepted; for a turn like t01 whose prompt holds the sentence in «...», only that sentence is the
reference. Nothing is copied or changed in the recordings. Refuses a root inside a Git repository.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from speech_common import SCRIPT_PATH, inside_git_repo, load_script, wav_name  # noqa: E402

QUOTED = re.compile(r"«([^»]+)»")


def reference_for(turn) -> str:
    m = QUOTED.search(turn.prompt_ar)
    return (m.group(1) if m else turn.prompt_ar).strip()


def build(root: Path, turns: list[str], speaker: str = "spk-000", script_path: Path = SCRIPT_PATH) -> Path:
    script = {t.turn: t for t in load_script(script_path).turns}
    rows = []
    for tid in turns:
        if tid not in script:
            raise ValueError(f"{tid} is not in the recording script")
        t = script[tid]
        if t.style != "read":
            raise ValueError(f"{tid} is a '{t.style}' turn: only read turns have a known reference")
        wav = root / speaker / wav_name(speaker, tid)
        if not wav.exists():
            raise FileNotFoundError(f"{wav} not found: record the turn first")
        rows.append({"file": f"../{speaker}/{wav.name}", "reference": reference_for(t), "speaker_id": speaker,
                     "turn": tid})
    out = root / "week1-wer" / "metadata.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "reference", "speaker_id", "turn"])
        w.writeheader()
        w.writerows(rows)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, required=True, help="the --out folder used with record_session.py")
    ap.add_argument("--turns", nargs="+", default=["t01", "t03", "t04"])
    ap.add_argument("--speaker", default="spk-000")
    ap.add_argument("--script", type=Path, default=SCRIPT_PATH)
    a = ap.parse_args(argv)
    if inside_git_repo(a.root):
        print("REFUSED: recordings never live inside a Git repository")
        return 2
    try:
        out = build(a.root, a.turns, a.speaker, a.script)
    except (ValueError, FileNotFoundError) as e:
        print(f"ERROR: {e}")
        return 2
    print(f"wrote {out} ({len(a.turns)} clips). Next:\n"
          f"  python models/speech/smoke_test.py --clips {out.parent} --threads 2 "
          "--out eval/results/speech-smoke-week1.json")
    return 0


if __name__ == "__main__":
    from speech_common import utf8_console

    utf8_console()
    raise SystemExit(main())
