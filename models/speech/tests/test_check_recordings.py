import csv
import hashlib
import json

import pytest

from check_recordings import Thresholds, check_file, check_session, main, write_reports
from conftest import make_wav, md_row
from speech_common import append_metadata


def _status(report, name):
    return next(f for f in report["files"] if f["file"].endswith(name))


def test_good_session_passes(good_session, small_script):
    rep = check_session(good_session, None, small_script, Thresholds())
    assert rep["summary"]["session_status"] == "PASS", rep["session_errors"]
    f = rep["files"][0]
    assert f["status"] == "PASS" and f["sample_rate"] == 16000 and f["channels"] == 1 and f["sample_width_bits"] == 16
    assert abs(f["duration_s"] - 2.0) < 1e-6 and f["silence_pct"] == 0 and f["clipping_pct"] == 0
    assert rep["speakers"]["spk-007"]["missing_turns"] == []


@pytest.mark.parametrize("kw,expected", [
    ({"rate": 44100}, "sample rate 44100 Hz != 16000 Hz"),
    ({"channels": 2}, "2 channels != 1 (mono)"),
    ({"width": 1}, "8-bit samples != 16-bit PCM"),
    ({"width": 4}, "32-bit samples != 16-bit PCM"),
])
def test_wrong_format_fails(tmp_path, kw, expected):
    p = make_wav(tmp_path / "spk-001_t01.wav", **kw)
    r = check_file(p, tmp_path, Thresholds())
    assert r.status == "FAIL" and expected in r.errors


def test_not_a_wav_and_missing_and_empty(tmp_path):
    bad = tmp_path / "spk-001_t01.wav"
    bad.write_bytes(b"ID3 this is an mp3 renamed")
    assert "not a WAV file (missing RIFF/WAVE header)" in check_file(bad, tmp_path, Thresholds()).errors
    assert "file does not exist" in check_file(tmp_path / "spk-001_t02.wav", tmp_path, Thresholds()).errors
    empty = make_wav(tmp_path / "spk-001_t03.wav", seconds=0)
    assert "empty audio (no samples)" in check_file(empty, tmp_path, Thresholds()).errors


def test_truncated_file_fails(tmp_path):
    p = make_wav(tmp_path / "spk-001_t01.wav", 2.0)
    data = p.read_bytes()
    p.write_bytes(data[: len(data) // 2])  # header still claims 2 s
    r = check_file(p, tmp_path, Thresholds())
    assert r.status == "FAIL" and any("truncated" in e for e in r.errors)


def test_silence_clipping_and_levels(tmp_path):
    th = Thresholds()
    silent = check_file(make_wav(tmp_path / "spk-001_t01.wav", kind="silence"), tmp_path, th)
    assert silent.status == "FAIL" and any("essentially silent" in e for e in silent.errors)
    half = check_file(make_wav(tmp_path / "spk-001_t02.wav", kind="half_silent"), tmp_path, th)
    assert half.status == "WARN" and any("a lot of silence" in w for w in half.warnings)
    clip = check_file(make_wav(tmp_path / "spk-001_t03.wav", kind="clip"), tmp_path, th)
    assert clip.status == "FAIL" and clip.clipping_pct > 1
    quiet = check_file(make_wav(tmp_path / "spk-001_t04.wav", kind="quiet"), tmp_path, th)
    assert quiet.status == "WARN" and any("low peak" in w for w in quiet.warnings)
    short = check_file(make_wav(tmp_path / "spk-001_t05.wav", 0.4), tmp_path, th)
    assert any("too short" in e for e in short.errors)


def test_thresholds_are_configurable(tmp_path):
    p = make_wav(tmp_path / "spk-001_t01.wav", kind="half_silent")
    assert check_file(p, tmp_path, Thresholds(max_silence_warn=0.9)).status == "PASS"
    f = tmp_path / "th.json"
    f.write_text(json.dumps({"max_silence_warn": 0.9}))
    assert Thresholds.from_file(f).max_silence_warn == 0.9
    f.write_text(json.dumps({"nope": 1}))
    with pytest.raises(ValueError):
        Thresholds.from_file(f)


@pytest.mark.parametrize("name", ["Ahmed_t01.wav", "spk-7_t1.wav", "spk-007-t01.wav", "spk-007_t01.WAV"])
def test_invalid_file_names(tmp_path, name):
    r = check_file(make_wav(tmp_path / name), tmp_path, Thresholds())
    assert r.status == "FAIL" and any("invalid file name" in e for e in r.errors)


def test_folder_must_match_speaker(tmp_path):
    p = make_wav(tmp_path / "spk-002" / "spk-001_t01.wav")
    assert any("folder spk-002" in e for e in check_file(p, tmp_path, Thresholds()).errors)


def test_duplicates_missing_turns_and_metadata(good_session, small_script):
    # identical content copied under another turn name
    (good_session / "spk-007" / "spk-007_t04.wav").write_bytes((good_session / "spk-007" / "spk-007_t01.wav").read_bytes())
    rep = check_session(good_session, None, small_script, Thresholds())
    assert _status(rep, "spk-007_t04.wav")["status"] == "FAIL"
    assert any("duplicate content" in e for e in _status(rep, "spk-007_t01.wav")["errors"])
    assert any("no metadata row" in e for e in _status(rep, "spk-007_t04.wav")["errors"])
    assert any("turns not in the script" in w for w in rep["session_warnings"])


def test_missing_turn_fails_unless_partial(good_session, small_script):
    (good_session / "spk-007" / "spk-007_t03.wav").unlink()
    rep = check_session(good_session, None, small_script, Thresholds())
    assert rep["summary"]["session_status"] == "FAIL"
    assert any("missing turns t03" in e for e in rep["session_errors"])
    assert any("as recorded but the file is missing" in e for e in rep["session_errors"])
    md = good_session / "metadata.csv"
    rows = list(csv.DictReader(md.open(encoding="utf-8")))
    rows[2]["recording_status"] = "skipped"  # an operator-skipped turn is not "missing"
    md.unlink()
    append_metadata(md, rows)
    rep = check_session(good_session, None, small_script, Thresholds())
    assert rep["summary"]["session_status"] == "PASS", rep["session_errors"]


def test_partial_session_is_a_warning(tmp_path, small_script):
    raw = tmp_path / "raw"
    make_wav(raw / "spk-009" / "spk-009_t01.wav")
    append_metadata(raw / "metadata.csv", [md_row("spk-009/spk-009_t01.wav")])
    rep = check_session(raw, None, small_script, Thresholds(), allow_partial=True)
    assert rep["summary"]["session_status"] == "WARN"


def test_invalid_metadata_values(good_session, small_script):
    md = good_session / "metadata.csv"
    rows = list(csv.DictReader(md.open(encoding="utf-8")))
    rows[0].update(dialect="alexandria", consent_ref="signed", gender="female", age_band="21")
    rows[1].update(duration_s="9.0")
    md.unlink()
    append_metadata(md, rows)
    rep = check_session(good_session, None, small_script, Thresholds())
    errs = " ".join(rep["session_errors"])
    for bad in ("invalid dialect", "invalid consent_ref", "invalid gender", "invalid age_band"):
        assert bad in errs
    assert any("differs from file" in w for w in _status(rep, "spk-007_t02.wav")["warnings"])


def test_missing_metadata_file(good_session, small_script):
    (good_session / "metadata.csv").unlink()
    rep = check_session(good_session, None, small_script, Thresholds())
    assert any("no metadata.csv" in e for e in rep["session_errors"])


def test_reports_and_cli_never_modify_audio(good_session, small_script, tmp_path, capsys):
    before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in good_session.rglob("*.wav")}
    out = tmp_path / "reports"
    code = main(["--input", str(good_session), "--script", str(small_script), "--output", str(out)])
    assert code == 0
    assert {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in good_session.rglob("*.wav")} == before
    rep = json.loads((out / "recording-check.json").read_text(encoding="utf-8"))
    assert rep["summary"]["files"] == 3
    rows = list(csv.DictReader((out / "recording-check.csv").open(encoding="utf-8-sig")))
    assert {r["status"] for r in rows} == {"PASS"} and "clipping_pct" in rows[0]
    assert "session status: PASS" in capsys.readouterr().out
    make_wav(good_session / "spk-007" / "spk-007_t02.wav".replace("t02", "t09"), kind="silence")
    assert main(["--input", str(good_session), "--script", str(small_script)]) == 1
    assert main(["--input", str(tmp_path / "nope")]) == 2


def test_write_reports_formats(good_session, small_script, tmp_path):
    rep = check_session(good_session, None, small_script, Thresholds())
    assert [p.suffix for p in write_reports(rep, tmp_path / "r", ["csv"])] == [".csv"]
