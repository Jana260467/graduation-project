"""Guided recording session for the speech test set (Student 2, Week 2). Run by the recording operator.

    python models/speech/record_session.py --out /data/speech/raw --speaker spk-007 --operator OP-1 \
        --dpo-approval-ref "DPO-2027-01" --room quiet --microphone headset
    python models/speech/record_session.py --list-devices
    python models/speech/record_session.py --out /data/speech/raw --resume /data/speech/raw/sessions/RS-20270112-007-01.json
    python models/speech/record_session.py --out /tmp/rehearsal --rehearsal --operator OP-1   # operator's own voice only

Flow: 1 session set-up -> 2 consent confirmation (nothing is recorded before it) -> 3 pseudonymous speaker ID
-> 4 audio device -> 5 microphone check -> 6-8 the numbered turns of the recording script, one WAV per turn
(Enter to start, Enter to stop; keep / re-record / skip / pause / quit) -> 9 pause and resume (state saved after
every turn) -> 10-12 files saved as spk-NNN_tNN.wav (16 kHz, mono, 16-bit PCM) with a metadata.csv row each
-> 13 check_recordings.py on the speaker's folder -> 14 session summary JSON.

Safety rules built in:
- refuses to record without a DPO approval reference for the protocol (--dpo-approval-ref) unless --rehearsal;
- refuses to record until the operator confirms the signed consent and types its reference (CONSENT-2027-0012);
- refuses to write recordings inside a Git repository;
- never asks for or stores a name: the speaker is spk-NNN only; spk-000 is reserved for rehearsals;
- never overwrites an existing turn file.

Needs `sounddevice` (PortAudio) on the recording laptop: pip install -r requirements-speech.txt
Works on Windows and Linux; tested in CI with a fake recorder (no microphone).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import wave
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audio_input import (  # noqa: E402
    format_device_table, input_devices, level_verdict, plan_capture, resample_to, usable_devices_hint,
)
from check_recordings import Thresholds, analyse_samples, check_session  # noqa: E402
from speech_common import (  # noqa: E402
    ALLOWED, CONSENT_RE, OPERATOR_RE, REHEARSAL_SPEAKER, SCRIPT_PATH, SPEAKER_RE, append_metadata,
    inside_git_repo, load_script, wav_name,
)

RATE, CHANNELS, WIDTH = 16000, 1, 2
MIC_CHECK_S = 5.0


class SessionAbort(Exception):
    """Raised to stop the session cleanly (state is kept for --resume)."""


# ---------------------------------------------------------------- audio back ends
class SoundDeviceRecorder:
    """Records mono int16 from a sounddevice input and returns it at 16 kHz.

    The device is opened at 16 kHz when it accepts it. Windows WASAPI / WDM-KS inputs often refuse 16 kHz
    (PaErrorCode -9997, the Week 1 microphone failure); they are then opened at a rate they accept (their default,
    usually 48 kHz) and resampled to 16 kHz with an anti-aliasing filter (audio_input.resample_to) before the take
    is checked or saved. `self.plan` says which way was used; it is stored in the session state.
    """

    def __init__(self, device=None):
        try:
            import sounddevice as sd
        except (ImportError, OSError) as e:  # OSError: PortAudio library missing
            raise RuntimeError(f"sounddevice/PortAudio is not available: {e}. "
                               "Install it with: pip install -r requirements-speech.txt") from e
        self.sd = sd
        self.device = device
        try:
            self.plan = plan_capture(sd, device)
        except ValueError as e:  # unknown device number or name
            raise RuntimeError(f"input device {device!r} not found: {e}. {usable_devices_hint(sd)}") from e
        self.capture_rate = self.plan.capture_rate

    @staticmethod
    def list_devices() -> str:
        try:
            import sounddevice as sd
        except (ImportError, OSError) as e:
            raise RuntimeError(f"sounddevice/PortAudio is not available: {e}. "
                               "Install it with: pip install -r requirements-speech.txt") from e
        return format_device_table(input_devices(sd))

    def _to_16k(self, audio):
        return resample_to(audio, self.capture_rate, RATE) if self.capture_rate != RATE else audio

    def record(self, wait_for_stop: Callable[[], None], max_s: float):
        import numpy as np

        chunks = []
        rate = self.capture_rate

        def cb(indata, frames, t, status):  # noqa: ARG001
            chunks.append(indata.copy())

        try:
            with self.sd.InputStream(samplerate=rate, channels=CHANNELS, dtype="int16", device=self.device,
                                     callback=cb):
                wait_for_stop()
        except self.sd.PortAudioError as e:
            raise RuntimeError(f"the microphone stopped working ({e}). {usable_devices_hint(self.sd)} "
                               "Continue with --resume <state file> --device N.") from e
        audio = np.concatenate(chunks)[:, 0] if chunks else np.zeros(0, dtype=np.int16)
        return self._to_16k(audio[: int(max_s * rate)])

    def record_seconds(self, seconds: float):
        try:
            rec = self.sd.rec(int(seconds * self.capture_rate), samplerate=self.capture_rate, channels=CHANNELS,
                              dtype="int16", device=self.device)
            self.sd.wait()
        except self.sd.PortAudioError as e:
            raise RuntimeError(f"the microphone could not be opened ({e}). {usable_devices_hint(self.sd)}") from e
        return self._to_16k(rec[:, 0])


# ---------------------------------------------------------------- session state
@dataclass
class SessionState:
    session_id: str
    speaker_id: str
    session_no: int
    recording_date: str
    operator: str
    consent_ref: str
    dpo_approval_ref: str
    room: str
    microphone: str
    dialect: str
    age_band: str
    gender: str
    rehearsal: bool
    script_id: str
    script_version: str
    device: str | None = None
    capture: str = ""  # e.g. "Headset (USB) [Windows WASAPI] - captured at 48000 Hz, resampled to 16 kHz"
    mic_check: dict = field(default_factory=dict)
    turns: dict = field(default_factory=dict)  # turn -> {"status", "file", "duration_s", "qc", ...}
    started_at: str = ""
    ended_at: str = ""
    status: str = "in_progress"

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)

    @classmethod
    def load(cls, path: Path) -> "SessionState":
        return cls(**json.loads(Path(path).read_text(encoding="utf-8")))


def write_wav(path: Path, samples) -> None:
    """Write int16 mono 16 kHz PCM atomically; never overwrite an existing file."""
    if path.exists():
        raise FileExistsError(f"{path} already exists: not overwriting a recording")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".part")
    os.close(fd)
    try:
        with wave.open(tmp, "wb") as w:
            w.setnchannels(CHANNELS)
            w.setsampwidth(WIDTH)
            w.setframerate(RATE)
            w.writeframes(samples.astype("<i2").tobytes())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def next_session_no(out: Path, speaker_id: str) -> int:
    sess_dir = out / "sessions"
    n = len(list(sess_dir.glob(f"RS-*-{speaker_id[4:]}-*.json"))) if sess_dir.exists() else 0
    return n + 1


def next_free_speaker(out: Path) -> str:
    used = {p.name for p in out.glob("spk-*") if p.is_dir()}
    for n in range(1, 1000):
        sid = f"spk-{n:03d}"
        if sid not in used:
            return sid
    raise RuntimeError("no free speaker id")


# ---------------------------------------------------------------- operator prompts
def choose(ask, say, question: str, allowed: set[str], default: str | None = None) -> str:
    opts = "/".join(sorted(allowed))
    while True:
        ans = ask(f"{question} [{opts}]{f' (default {default})' if default else ''}: ").strip() or (default or "")
        if ans in allowed:
            return ans
        say(f"  please answer one of: {opts}")


def confirm_consent(ask, say, rehearsal: bool) -> str:
    """STEP 2. Returns the consent reference, or raises SessionAbort. Nothing is recorded before this."""
    if rehearsal:
        say("REHEARSAL: operator's own voice only. No participant may be recorded in this mode.")
        return "CONSENT-0000-0000"
    say("STEP 2 - CONSENT. Nothing is recorded before this step is complete.")
    ok = ask("Has the participant read and SIGNED the DPO-approved recording consent form? (yes/no): ")
    if ok.strip().lower() not in {"yes", "y"}:
        raise SessionAbort("no signed consent: session stopped, nothing recorded")
    for _ in range(3):
        ref = ask("Consent form reference (e.g. CONSENT-2027-0012; the form itself stays in the locked file): ").strip()
        if CONSENT_RE.match(ref):
            return ref
        say("  that does not look like CONSENT-YYYY-NNNN")
    raise SessionAbort("no valid consent reference: session stopped, nothing recorded")


# ---------------------------------------------------------------- the session
class RecordingSession:
    def __init__(self, out: Path, script_path: Path, recorder, ask: Callable[[str], str] = input,
                 say: Callable[[str], None] = print, thresholds: Thresholds | None = None,
                 max_turn_s: float = 180.0, allow_repo_output: bool = False):
        self.out = Path(out)
        self.script_path = Path(script_path)
        self.script = load_script(script_path)
        self.recorder = recorder
        self.ask, self.say = ask, say
        self.th = thresholds or Thresholds()
        self.max_turn_s = max_turn_s
        if inside_git_repo(self.out) and not allow_repo_output:
            raise SystemExit(f"refusing to record inside a Git repository ({self.out}). "
                             "Use the on-site data folder, e.g. /data/speech/raw")

    def mic_check(self, st: SessionState) -> None:
        """STEP 5. Blocks on TOO QUIET / TOO LOUD / NO SIGNAL until the operator fixes it or overrides with 'c'
        (the override is written to the session state). LOW (a little under the protocol window) is allowed."""
        self.say(f"STEP 5 - MICROPHONE CHECK: the speaker reads the first sentence for {MIC_CHECK_S:.0f} s.")
        plan = getattr(self.recorder, "plan", None)
        if plan is not None:
            self.say(f"  input: {plan.describe()}")
        while True:
            self.ask("Press Enter to start the microphone check")
            samples = self.recorder.record_seconds(MIC_CHECK_S)
            s = analyse_samples(samples, RATE, self.th)
            verdict, advice = level_verdict(s, self.th.max_clip_warn)
            self.say(f"  peak {s['peak_dbfs']} dBFS (target -12 to -6) · speech RMS {s['speech_rms_dbfs']} dBFS · "
                     f"silence {s['silence_pct']}% · clipping {s['clipping_pct']}% -> {verdict}")
            for line in advice:
                self.say(f"    - {line}")
            st.mic_check = {**{k: v for k, v in s.items() if k != "dc"}, "verdict": verdict, "override": False}
            if verdict in {"OK", "LOW"}:
                return
            ans = self.ask("Fix it and repeat the check (Enter), or type 'c' to continue anyway (logged): ")
            if ans.strip().lower() == "c":
                st.mic_check["override"] = True
                self.say("  continuing with a level problem: this is recorded in the session state")
                return

    def record_turn(self, st: SessionState, turn) -> str:
        """Returns 'kept', 'skipped', 'pause' or raises SessionAbort."""
        spk_dir = self.out / st.speaker_id
        path = spk_dir / wav_name(st.speaker_id, turn.turn)
        if path.exists():
            self.say(f"  {path.name} already exists - turn already recorded, moving on")
            return "kept"
        self.say(f"\n--- {turn.turn} ({turn.style}, about {turn.target_s} s) ---")
        self.say(f"  SAY: {turn.prompt_ar}")
        if turn.prompt_en:
            self.say(f"  ({turn.prompt_en})")
        while True:
            cmd = self.ask("Enter = start recording · s = skip turn · p = pause session · q = quit: ").strip().lower()
            if cmd == "q":
                raise SessionAbort("operator quit")
            if cmd == "p":
                return "pause"
            if cmd == "s":
                reason = self.ask("Reason for skipping (no names): ").strip()
                st.turns[turn.turn] = {"status": "skipped", "reason": reason}
                return "skipped"
            samples = self.recorder.record(lambda: self.ask("  RECORDING... press Enter to stop"), self.max_turn_s)
            s = analyse_samples(samples, RATE, self.th)
            dur = len(samples) / RATE
            problems = []
            if dur < self.th.min_duration_s:
                problems.append(f"too short ({dur:.1f} s)")
            if s["clipping_pct"] / 100 > self.th.max_clip_warn:
                problems.append(f"clipping {s['clipping_pct']}%")
            if s["silence_pct"] / 100 > self.th.max_silence_warn:
                problems.append(f"silence {s['silence_pct']}%")
            if s["peak_dbfs"] < self.th.min_peak_dbfs:
                problems.append(f"quiet (peak {s['peak_dbfs']} dBFS)")
            self.say(f"  {dur:.1f} s · peak {s['peak_dbfs']} dBFS · silence {s['silence_pct']}% · "
                     f"clipping {s['clipping_pct']}%" + (f"  WARNING: {', '.join(problems)}" if problems else "  OK"))
            choice = self.ask("k = keep · r = re-record (default r if there is a warning, else k): ").strip().lower()
            choice = choice or ("r" if problems else "k")
            if choice == "r":
                self.say("  take discarded (it was never written to disk); recording again")
                continue
            write_wav(path, samples)
            st.turns[turn.turn] = {"status": "recorded", "file": f"{st.speaker_id}/{path.name}",
                                   "duration_s": round(dur, 3), "item_id": turn.item_id, "style": turn.style,
                                   "live_warnings": problems}
            return "kept"

    def run(self, st: SessionState, state_path: Path) -> SessionState:
        self.say(f"STEP 6-8 - {len(self.script.turns)} turns, about {self.script.target_total_s // 60} min of speech. "
                 "Remind the speaker: never say your name.")
        for turn in self.script.turns:
            if st.turns.get(turn.turn, {}).get("status") in {"recorded", "skipped"}:
                continue
            while True:
                res = self.record_turn(st, turn)
                st.save(state_path)
                if res != "pause":
                    break
                self.say("SESSION PAUSED. State saved. Press Enter to resume, or 'q' to stop "
                         f"(resume later with --resume {state_path}).")
                if self.ask("").strip().lower() == "q":
                    raise SessionAbort("paused and stopped by the operator")
        return st


def metadata_rows(st: SessionState, script, only_new: bool = False) -> list[dict]:
    rows = []
    by_turn = {t.turn: t for t in script.turns}
    for turn_id, t in sorted(st.turns.items()):
        if t["status"] not in {"recorded", "skipped"} or (only_new and t.get("in_metadata")):
            continue
        rows.append({
            "file": t.get("file", f"{st.speaker_id}/{wav_name(st.speaker_id, turn_id)}"),
            "speaker_id": st.speaker_id, "session_id": st.session_id, "recording_date": st.recording_date,
            "session_no": st.session_no, "turn": turn_id, "item_id": by_turn[turn_id].item_id or "",
            "style": by_turn[turn_id].style, "room": st.room, "microphone": st.microphone, "dialect": st.dialect,
            "age_band": st.age_band, "gender": st.gender, "consent_ref": st.consent_ref,
            "duration_s": t.get("duration_s", 0), "validation_status": "NOT_CHECKED",
            "recording_status": "rehearsal" if st.rehearsal else t["status"],
            "rerecord_required": "no", "operator": st.operator, "notes": t.get("reason", ""), "reference": "",
        })
    return rows


def finish(st: SessionState, session: RecordingSession, state_path: Path, say=print) -> dict:
    """Write metadata rows, run the checker on the speaker's folder and write the session summary."""
    md_path = session.out / "metadata.csv"
    rows = metadata_rows(st, session.script)  # every turn of this session, for the check
    report = None
    spk_dir = session.out / st.speaker_id
    if spk_dir.exists():
        # check against a temporary metadata view of this session, then store the statuses
        tmp_md = session.out / "sessions" / f"{st.session_id}.metadata.csv"
        if tmp_md.exists():
            tmp_md.unlink()
        append_metadata(tmp_md, rows)
        report = check_session(spk_dir, tmp_md, session.script_path, session.th,
                               allow_partial=st.status != "complete")
        tmp_md.unlink()
        status_by_file = {Path(f["file"]).name: f["status"] for f in report["files"]}
        for r in rows:
            name = Path(r["file"]).name
            if name in status_by_file:
                r["validation_status"] = status_by_file[name]
                r["rerecord_required"] = "yes" if status_by_file[name] == "FAIL" else "no"
    new_rows = [r for r in rows if not st.turns[r["turn"]].get("in_metadata")]
    append_metadata(md_path, new_rows)
    for r in new_rows:  # a resumed session must not append the same rows twice
        st.turns[r["turn"]]["in_metadata"] = True
    st.ended_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    st.save(state_path)
    recorded = [t for t in st.turns.values() if t["status"] == "recorded"]
    summary = {
        "session_id": st.session_id, "speaker_id": st.speaker_id, "status": st.status, "rehearsal": st.rehearsal,
        "turns_expected": len(session.script.turns), "turns_recorded": len(recorded),
        "turns_skipped": sum(1 for t in st.turns.values() if t["status"] == "skipped"),
        "speech_s": round(sum(t.get("duration_s", 0) for t in recorded), 1),
        "check": report["summary"] if report else None,
        "capture": st.capture, "mic_check": st.mic_check,
        "rerecord": [r["turn"] for r in rows if r["rerecord_required"] == "yes"],
    }
    (session.out / "sessions" / f"{st.session_id}.summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    say("\nSTEP 14 - SESSION SUMMARY")
    say(f"  {summary['session_id']} · {summary['speaker_id']} · {summary['status']} · recorded "
        f"{summary['turns_recorded']}/{summary['turns_expected']} turns · {summary['speech_s']} s of speech")
    if report:
        s = report["summary"]
        say(f"  check: PASS {s['PASS']} · WARN {s['WARN']} · FAIL {s['FAIL']} -> {s['session_status']}")
    if summary["rerecord"]:
        say(f"  RE-RECORD: {', '.join(summary['rerecord'])}")
    say(f"  metadata rows appended to {md_path} · summary in {session.out / 'sessions'}")
    return summary


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, help="on-site data folder, e.g. /data/speech/raw (never inside Git)")
    ap.add_argument("--script", type=Path, default=SCRIPT_PATH)
    ap.add_argument("--speaker", help="pseudonym spk-NNN (default: next free number in --out)")
    ap.add_argument("--operator", help="operator pseudonym, e.g. OP-1")
    ap.add_argument("--dpo-approval-ref", default=os.environ.get("SPEECH_DPO_APPROVAL_REF", ""),
                    help="reference of the DPO's approval of the recording protocol (required unless --rehearsal)")
    ap.add_argument("--room", choices=sorted(ALLOWED["room"]))
    ap.add_argument("--microphone", choices=sorted(ALLOWED["microphone"]))
    ap.add_argument("--device", help="input device index or name (see --list-devices)")
    ap.add_argument("--list-devices", action="store_true")
    ap.add_argument("--resume", type=Path, help="session state JSON to continue")
    ap.add_argument("--rehearsal", action="store_true", help="operator rehearsal as spk-000, no participant")
    ap.add_argument("--skip-mic-check", action="store_true")
    ap.add_argument("--max-turn-s", type=float, default=180.0)
    ap.add_argument("--config", type=Path, help="JSON with default values for any of these options")
    return ap


def main(argv=None, recorder_factory=None, ask=input, say=print) -> int:
    ap = build_parser()
    a = ap.parse_args(argv)
    if a.config:
        defaults = json.loads(a.config.read_text(encoding="utf-8"))
        ap.set_defaults(**{k.replace("-", "_"): v for k, v in defaults.items()})
        a = ap.parse_args(argv)
    make_recorder = recorder_factory or (lambda dev: SoundDeviceRecorder(dev))
    if a.list_devices:
        try:
            say(SoundDeviceRecorder.list_devices())
        except RuntimeError as e:
            say(f"ERROR: {e}")
            return 5
        return 0
    if not a.out:
        ap.error("--out is required")
    if not a.rehearsal and not a.dpo_approval_ref.strip():
        say("REFUSED: no DPO approval reference for the recording protocol (--dpo-approval-ref). "
            "Recording participants needs the DPO's approval first (docs/recording-protocol.md §1).")
        return 3
    if inside_git_repo(a.out):
        say(f"REFUSED: {a.out} is inside a Git repository. Recordings go to the on-site data folder, "
            "e.g. /data/speech/raw (docs/recording-protocol.md §5).")
        return 2
    a.out.mkdir(parents=True, exist_ok=True)
    try:
        if a.resume:
            st = SessionState.load(a.resume)
            state_path = a.resume
            say(f"Resuming {st.session_id} for {st.speaker_id}: {len(st.turns)} turns already handled")
            device = st.device
        else:
            say("STEP 1 - SESSION SET-UP")
            operator = a.operator or ask("Operator pseudonym (e.g. OP-1): ").strip()
            if not OPERATOR_RE.match(operator):
                say("REFUSED: operator must be a pseudonym like OP-1")
                return 2
            consent_ref = confirm_consent(ask, say, a.rehearsal)  # STEP 2: before anything else for the speaker
            say("STEP 3 - PSEUDONYMOUS SPEAKER ID (never a name)")
            speaker = REHEARSAL_SPEAKER if a.rehearsal else (a.speaker or next_free_speaker(a.out))
            if not SPEAKER_RE.match(speaker) or (speaker == REHEARSAL_SPEAKER and not a.rehearsal):
                say("REFUSED: speaker must be spk-NNN (spk-000 is for rehearsals only)")
                return 2
            say(f"  speaker id: {speaker}")
            dialect = choose(ask, say, "Dialect region (self-described)", ALLOWED["dialect"])
            age_band = choose(ask, say, "Age band", ALLOWED["age_band"], "undisclosed")
            gender = choose(ask, say, "Gender", ALLOWED["gender"], "undisclosed")
            room = a.room or choose(ask, say, "Room", ALLOWED["room"], "quiet")
            mic = a.microphone or choose(ask, say, "Microphone", ALLOWED["microphone"], "headset")
            script = load_script(a.script)
            n = next_session_no(a.out, speaker)
            today = date.today()
            st = SessionState(
                session_id=f"RS-{today:%Y%m%d}-{speaker[4:]}-{n:02d}", speaker_id=speaker, session_no=n,
                recording_date=today.isoformat(), operator=operator, consent_ref=consent_ref,
                dpo_approval_ref=a.dpo_approval_ref or "REHEARSAL", room=room, microphone=mic, dialect=dialect,
                age_band=age_band, gender=gender, rehearsal=a.rehearsal, script_id=script.script_id,
                script_version=script.version, started_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
            state_path = a.out / "sessions" / f"{st.session_id}.json"
            say("STEP 4 - AUDIO DEVICE")
            device = a.device
            if device is None and recorder_factory is None:
                say(SoundDeviceRecorder.list_devices())
                device = ask("Input device index or name (Enter = system default): ").strip() or None
            st.device = device
            st.save(state_path)
        dev = int(device) if isinstance(device, str) and device.isdigit() else device
        recorder = make_recorder(dev)
        plan = getattr(recorder, "plan", None)
        if plan is not None:
            st.capture = plan.describe()
            say(f"  microphone: {st.capture}")
            st.save(state_path)
        session = RecordingSession(a.out, a.script, recorder, ask, say, max_turn_s=a.max_turn_s,
                                   allow_repo_output=False)
        if not a.resume and not a.skip_mic_check:
            session.mic_check(st)
            st.save(state_path)
        try:
            session.run(st, state_path)
            st.status = "complete"
        except SessionAbort as e:
            st.status = "stopped"
            say(f"Session stopped: {e}")
        finish(st, session, state_path, say)
        return 0 if st.status == "complete" else 4
    except SessionAbort as e:
        say(f"Session not started: {e}")
        return 3
    except (KeyboardInterrupt, EOFError):
        say("\nInterrupted. Turns already kept are saved; continue later with --resume <session state JSON>.")
        return 4
    except RuntimeError as e:
        say(f"ERROR: {e}")
        return 5


if __name__ == "__main__":
    from speech_common import utf8_console

    utf8_console()
    raise SystemExit(main())
