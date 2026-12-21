import csv
import json
import wave

import numpy as np
import pytest

import record_session as rs


class FakeRecorder:
    """Stands in for the microphone in tests: returns a synthetic tone (never a person's voice)."""

    def __init__(self, seconds=2.0, kind="tone"):
        self.seconds, self.kind, self.takes = seconds, kind, 0

    def _tone(self, seconds):
        t = np.arange(int(seconds * rs.RATE)) / rs.RATE
        amp = 0.3 + 0.01 * self.takes  # each take differs, like real speech
        x = amp * np.sin(2 * np.pi * 220 * t) if self.kind == "tone" else np.zeros_like(t)
        return (x * 32767).astype(np.int16)

    def record(self, wait_for_stop, max_s):
        wait_for_stop()
        self.takes += 1
        return self._tone(min(self.seconds, max_s))

    def record_seconds(self, seconds):
        return self._tone(seconds)


def scripted(answers):
    it = iter(answers)
    asked = []

    def ask(prompt):
        asked.append(prompt)
        try:
            return next(it)
        except StopIteration:
            raise AssertionError(f"unexpected prompt: {prompt}") from None
    ask.asked = asked
    return ask


BASE = ["--operator", "OP-1", "--room", "quiet", "--microphone", "headset", "--speaker", "spk-007"]
SETUP = ["yes", "CONSENT-2027-0007", "cairo", "18-24", "F", ""]  # consent, ref, dialect, age, gender, mic check
TURN = ["", "", ""]  # start, stop, keep


def run_main(tmp_path, args, answers, recorder=None, script=None):
    out = tmp_path / "data"
    rec = recorder or FakeRecorder()
    argv = ["--out", str(out), *args] + (["--script", str(script)] if script else [])
    lines = []
    code = rs.main(argv, recorder_factory=lambda dev: rec, ask=scripted(answers), say=lines.append)
    return code, out, "\n".join(lines)


def test_full_session_creates_files_metadata_and_summary(tmp_path, small_script):
    code, out, log = run_main(tmp_path, [*BASE, "--dpo-approval-ref", "DPO-2027-01"], SETUP + TURN * 3,
                              script=small_script)
    assert code == 0, log
    files = sorted(p.name for p in (out / "spk-007").glob("*.wav"))
    assert files == ["spk-007_t01.wav", "spk-007_t02.wav", "spk-007_t03.wav"]
    with wave.open(str(out / "spk-007" / "spk-007_t01.wav")) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (16000, 1, 2)
    rows = list(csv.DictReader((out / "metadata.csv").open(encoding="utf-8")))
    assert len(rows) == 3 and {r["validation_status"] for r in rows} == {"PASS"}
    assert rows[0]["consent_ref"] == "CONSENT-2027-0007" and rows[0]["speaker_id"] == "spk-007"
    summary = json.loads(next((out / "sessions").glob("*.summary.json")).read_text(encoding="utf-8"))
    assert summary["turns_recorded"] == 3 and summary["status"] == "complete" and summary["check"]["FAIL"] == 0
    assert "Ahmed" not in (out / "metadata.csv").read_text(encoding="utf-8")


def test_refuses_without_dpo_approval_reference(tmp_path, small_script):
    code, out, log = run_main(tmp_path, BASE, [], script=small_script)
    assert code == 3 and "DPO approval" in log and not (out / "spk-007").exists()


def test_refuses_without_signed_consent(tmp_path, small_script):
    code, out, log = run_main(tmp_path, [*BASE, "--dpo-approval-ref", "D-1"], ["no"], script=small_script)
    assert code == 3 and "no signed consent" in log
    assert not list(out.rglob("*.wav"))


def test_refuses_bad_consent_reference(tmp_path, small_script):
    code, out, _ = run_main(tmp_path, [*BASE, "--dpo-approval-ref", "D-1"], ["yes", "x", "y", "z"], script=small_script)
    assert code == 3 and not list(out.rglob("*.wav"))


def test_refuses_to_record_inside_git(tmp_path, small_script):
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    with pytest.raises(SystemExit):
        rs.RecordingSession(repo / "data", small_script, FakeRecorder(), lambda p: "", lambda m: None)


def test_skip_rerecord_and_pause_resume(tmp_path, small_script):
    rec = FakeRecorder()
    # t01: record, then re-record (r), then keep · t02: skip with reason · t03: pause, then quit
    answers = SETUP + ["", "", "r", "", "", "k"] + ["s", "speaker coughing"] + ["p", "q"]
    code, out, log = run_main(tmp_path, [*BASE, "--dpo-approval-ref", "D-1"], answers, recorder=rec,
                              script=small_script)
    assert code == 4 and "stopped" in log
    assert sorted(p.name for p in (out / "spk-007").glob("*.wav")) == ["spk-007_t01.wav"]
    state = next(p for p in (out / "sessions").glob("RS-*.json") if not p.name.endswith("summary.json"))
    # resume: only t03 is left
    code, out, log = run_main(tmp_path, ["--resume", str(state), "--dpo-approval-ref", "D-1"], TURN, recorder=rec,
                              script=small_script)
    assert code == 0, log
    rows = list(csv.DictReader((out / "metadata.csv").open(encoding="utf-8")))
    assert sorted(r["turn"] for r in rows) == ["t01", "t02", "t03"]  # no duplicate rows after resume
    assert next(r for r in rows if r["turn"] == "t02")["recording_status"] == "skipped"


def test_silent_take_suggests_rerecord(tmp_path, small_script):
    rec = FakeRecorder(kind="silence")
    answers = SETUP[:5] + ["", "c"] + ["", "", "k"] + ["q"]  # mic check too quiet -> continue anyway; keep a bad take
    code, out, log = run_main(tmp_path, [*BASE, "--dpo-approval-ref", "D-1"], answers, recorder=rec,
                              script=small_script)
    assert "NO SIGNAL" in log and "WARNING" in log  # digital silence = muted or wrong device (mic fix)
    rows = list(csv.DictReader((out / "metadata.csv").open(encoding="utf-8")))
    assert rows[0]["validation_status"] == "FAIL" and rows[0]["rerecord_required"] == "yes"
    assert "RE-RECORD: t01" in log


def test_rehearsal_uses_reserved_speaker(tmp_path, small_script):
    args = ["--operator", "OP-2", "--room", "quiet", "--microphone", "laptop", "--rehearsal"]
    code, out, log = run_main(tmp_path, args, ["other", "undisclosed", "undisclosed", ""] + TURN * 3,
                              script=small_script)
    assert code == 0, log
    rows = list(csv.DictReader((out / "metadata.csv").open(encoding="utf-8")))
    assert {r["speaker_id"] for r in rows} == {"spk-000"} and {r["recording_status"] for r in rows} == {"rehearsal"}


def test_write_wav_never_overwrites(tmp_path):
    p = tmp_path / "spk-001_t01.wav"
    rs.write_wav(p, np.zeros(1600, dtype=np.int16))
    with pytest.raises(FileExistsError):
        rs.write_wav(p, np.zeros(1600, dtype=np.int16))
    assert not list(tmp_path.glob("*.part"))


def test_next_free_speaker(tmp_path):
    (tmp_path / "spk-001").mkdir()
    (tmp_path / "spk-002").mkdir()
    assert rs.next_free_speaker(tmp_path) == "spk-003"


def test_sounddevice_missing_is_a_clear_error(monkeypatch):
    import builtins

    real = builtins.__import__

    def fake(name, *a, **k):
        if name == "sounddevice":
            raise OSError("PortAudio library not found")
        return real(name, *a, **k)
    monkeypatch.setattr(builtins, "__import__", fake)
    with pytest.raises(RuntimeError, match="requirements-speech.txt"):
        rs.SoundDeviceRecorder()


def test_main_refuses_git_folder_before_any_question(tmp_path, small_script):
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    lines = []
    code = rs.main(["--out", str(repo / "data"), "--rehearsal", "--operator", "OP-1", "--script", str(small_script)],
                   recorder_factory=lambda d: FakeRecorder(), ask=scripted([]), say=lines.append)
    assert code == 2 and "inside a Git repository" in lines[0] and not (repo / "data").exists()


def test_interrupt_is_clean(tmp_path, small_script):
    def ask(prompt):
        raise KeyboardInterrupt
    lines = []
    code = rs.main(["--out", str(tmp_path / "d"), "--rehearsal", "--operator", "OP-1", "--script", str(small_script)],
                   recorder_factory=lambda d: FakeRecorder(), ask=ask, say=lines.append)
    assert code == 4 and "Interrupted" in lines[-1]
