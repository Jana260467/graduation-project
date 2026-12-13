"""Synthetic audio for tests only. These are generated tones and silence, never participant recordings."""
import json
import wave
from pathlib import Path

import numpy as np
import pytest

from speech_common import METADATA_COLUMNS, append_metadata


def make_wav(path: Path, seconds: float = 2.0, rate: int = 16000, channels: int = 1, width: int = 2,
             kind: str = "tone", amp: float = 0.3) -> Path:
    """kind: tone (speech-like level), silence, clip (hard-clipped), quiet, half_silent."""
    path.parent.mkdir(parents=True, exist_ok=True)
    n = int(seconds * rate)
    t = np.arange(n) / rate
    if kind == "silence":
        x = np.zeros(n)
    elif kind == "clip":
        x = np.clip(1.5 * np.sin(2 * np.pi * 220 * t), -1, 1)
    elif kind == "quiet":
        x = 0.01 * np.sin(2 * np.pi * 220 * t)
    elif kind == "half_silent":
        x = amp * np.sin(2 * np.pi * 220 * t)
        x[: int(0.8 * n)] = 0
    else:
        x = amp * np.sin(2 * np.pi * 220 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
    if width == 2:
        data = (x * 32767).astype("<i2")
    elif width == 1:
        data = ((x * 127) + 128).astype(np.uint8)
    else:
        data = (x * (2 ** 31 - 1)).astype("<i4")
    if channels > 1:
        data = np.repeat(data[:, None], channels, axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(width)
        w.setframerate(rate)
        w.writeframes(data.tobytes())
    return path


def md_row(file: str, **over) -> dict:
    spk, turn = Path(file).name[:7], Path(file).name[8:11]
    row = {"file": file, "speaker_id": spk, "session_id": f"RS-20270112-{spk[4:]}-01", "recording_date": "2027-01-12",
           "session_no": "1", "turn": turn, "item_id": "", "style": "read", "room": "quiet", "microphone": "headset",
           "dialect": "cairo", "age_band": "18-24", "gender": "F", "consent_ref": "CONSENT-2027-0001",
           "duration_s": "2.0", "validation_status": "NOT_CHECKED", "recording_status": "recorded",
           "rerecord_required": "no", "operator": "OP-1", "notes": "", "reference": ""}
    row.update(over)
    return {c: row.get(c, "") for c in METADATA_COLUMNS}


@pytest.fixture
def small_script(tmp_path):
    doc = {"script_id": "TEST", "version": "0.0.1", "status": "test",
           "turns": [{"turn": f"t0{i}", "style": "read", "prompt_ar": "اقرأ", "prompt_en": "read",
                      "item_id": None, "source": "test", "target_s": 2} for i in (1, 2, 3)]}
    p = tmp_path / "script.json"
    p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    return p


@pytest.fixture
def good_session(tmp_path):
    """raw/spk-007 with turns t01-t03 and matching metadata.csv."""
    raw = tmp_path / "raw"
    rows = []
    for t in ("t01", "t02", "t03"):
        f = f"spk-007/spk-007_{t}.wav"
        make_wav(raw / f, 2.0, amp=0.3 + 0.01 * int(t[1:]))  # different content per file
        rows.append(md_row(f))
    append_metadata(raw / "metadata.csv", rows)
    return raw


__all__ = ["make_wav", "md_row"]
