"""Check speech test-set recordings before they are uploaded (Student 2, Week 2).

Read-only: this tool never modifies, moves or deletes a recording.

    python models/speech/check_recordings.py --input /data/speech/raw --output /data/speech/reports
    python models/speech/check_recordings.py --input /data/speech/raw/spk-007 --metadata /data/speech/raw/metadata.csv \
        --output ./reports --format json csv --allow-partial

Checks per file: exists and readable · RIFF/WAVE PCM · 16 kHz · mono · 16-bit · duration · empty or
truncated data · silence share · clipping share · peak and speech level · DC offset · file name
(spk-007_t03.wav) · speaker folder matches the name · duplicate content · metadata row present and valid.
Checks per session: missing speaker turns (against the recording script) · duplicate speaker/turn ·
metadata rows without audio.

Exit code: 0 when the session status is PASS or WARN, 1 when it is FAIL, 2 on a usage error.
Thresholds are configurable (--thresholds file.json or flags) and documented in Thresholds below
and in docs/recording-protocol.md section 9.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
import wave
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from speech_common import (  # noqa: E402
    RECORDING_FORMAT, SCRIPT_PATH, load_script, parse_filename, read_metadata, validate_metadata_row,
)

TOOL_VERSION = "check_recordings 0.2.0"
FULL_SCALE = 32768.0


@dataclass
class Thresholds:
    """Quality thresholds. Defaults follow common speech-corpus practice; tune them on the first real sessions.

    min_duration_s       shortest acceptable turn. A read question is ~5-12 s, so <1 s means a false start.
    max_duration_s       longest acceptable turn (the longest scripted turn is 60 s; 180 s catches a forgotten stop).
    frame_ms             analysis frame length for silence/level (30 ms, a usual speech frame).
    silence_dbfs         a frame quieter than this RMS level counts as silence (-50 dBFS ~ quiet room noise floor).
    max_silence_warn     WARN when more than this share of frames is silence (pauses are normal; 60% is a lot).
    max_silence_fail     FAIL when more than this share is silence (the turn is essentially empty).
    clip_level           a sample at or above this share of full scale counts as clipped.
    max_clip_warn        WARN above this share of clipped samples (0.1%).
    max_clip_fail        FAIL above this share of clipped samples (1%: audible distortion).
    min_speech_rms_dbfs  WARN when the speech frames' RMS is below this (too quiet; protocol peaks -12..-6 dBFS).
    min_peak_dbfs        WARN when the peak is below this (microphone far away or gain too low).
    max_dc_offset        WARN when the mean sample value exceeds this share of full scale.
    duration_tolerance_s WARN when metadata duration_s differs from the file by more than this.
    """

    min_duration_s: float = 1.0
    max_duration_s: float = 180.0
    frame_ms: int = 30
    silence_dbfs: float = -50.0
    max_silence_warn: float = 0.60
    max_silence_fail: float = 0.95
    clip_level: float = 0.999
    max_clip_warn: float = 0.001
    max_clip_fail: float = 0.01
    min_speech_rms_dbfs: float = -40.0
    min_peak_dbfs: float = -30.0
    max_dc_offset: float = 0.05
    duration_tolerance_s: float = 0.5

    @classmethod
    def from_file(cls, path: Path) -> "Thresholds":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        unknown = set(data) - set(cls.__dataclass_fields__)
        if unknown:
            raise ValueError(f"unknown threshold(s): {', '.join(sorted(unknown))}")
        return cls(**data)


@dataclass
class FileResult:
    file: str
    status: str = "PASS"
    speaker_id: str = ""
    turn: str = ""
    duration_s: float | None = None
    sample_rate: int | None = None
    channels: int | None = None
    sample_width_bits: int | None = None
    silence_pct: float | None = None
    clipping_pct: float | None = None
    peak_dbfs: float | None = None
    speech_rms_dbfs: float | None = None
    sha256: str = ""
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def finish(self) -> "FileResult":
        self.status = "FAIL" if self.errors else "WARN" if self.warnings else "PASS"
        return self


def _db(x: float) -> float:
    return round(20 * math.log10(x), 1) if x > 0 else -120.0


def analyse_samples(samples, rate: int, th: Thresholds) -> dict:
    """Silence, clipping and level statistics for int16 mono samples (a numpy array)."""
    import numpy as np

    x = samples.astype(np.float64) / FULL_SCALE
    n = len(x)
    if n == 0:
        return {"silence_pct": 100.0, "clipping_pct": 0.0, "peak_dbfs": -120.0, "speech_rms_dbfs": -120.0, "dc": 0.0}
    frame = max(1, int(rate * th.frame_ms / 1000))
    usable = (n // frame) * frame or n
    frames = x[:usable].reshape(-1, min(frame, usable))
    rms = np.sqrt(np.mean(frames ** 2, axis=1))
    rms_db = np.where(rms > 0, 20 * np.log10(np.maximum(rms, 1e-12)), -120.0)
    silent = rms_db < th.silence_dbfs
    speech = rms[~silent]
    clipped = np.count_nonzero(np.abs(samples.astype(np.int32)) >= int(th.clip_level * FULL_SCALE) - 1)
    return {
        "silence_pct": round(100.0 * float(np.mean(silent)), 2),
        "clipping_pct": round(100.0 * clipped / n, 3),
        "peak_dbfs": _db(float(np.max(np.abs(x)))),
        "speech_rms_dbfs": _db(float(np.sqrt(np.mean(speech ** 2)))) if speech.size else -120.0,
        "dc": float(np.mean(x)),
    }


def check_file(path: Path, root: Path, th: Thresholds) -> FileResult:
    """Check one file. Never raises for a bad file: problems become errors in the result."""
    import numpy as np

    rel = path.relative_to(root).as_posix() if path.is_relative_to(root) else path.name
    r = FileResult(file=rel)
    parsed = parse_filename(path.name)
    if parsed is None:
        r.error(f"invalid file name {path.name!r}: expected spk-NNN_tNN.wav (pseudonym, no personal names)")
    else:
        r.speaker_id, r.turn = parsed
        if path.parent != root and path.parent.name.startswith("spk-") and path.parent.name != r.speaker_id:
            r.error(f"file is in folder {path.parent.name} but its name says {r.speaker_id}")
    if not path.exists():
        r.error("file does not exist")
        return r.finish()
    try:
        data = path.read_bytes()
    except OSError as e:
        r.error(f"file is not readable: {e.strerror or e}")
        return r.finish()
    r.sha256 = hashlib.sha256(data).hexdigest()
    if len(data) < 44 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        r.error("not a WAV file (missing RIFF/WAVE header)")
        return r.finish()
    try:
        with wave.open(str(path), "rb") as w:
            rate, ch, width, nframes = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
            raw = w.readframes(nframes)
    except (wave.Error, EOFError) as e:
        r.error(f"corrupted or non-PCM WAV: {e}")
        return r.finish()
    r.sample_rate, r.channels, r.sample_width_bits = rate, ch, 8 * width
    if rate != RECORDING_FORMAT["sample_rate"]:
        r.error(f"sample rate {rate} Hz != 16000 Hz")
    if ch != RECORDING_FORMAT["channels"]:
        r.error(f"{ch} channels != 1 (mono)")
    if width != RECORDING_FORMAT["sample_width_bytes"]:
        r.error(f"{8 * width}-bit samples != 16-bit PCM")
    frame_bytes = ch * width
    got_frames = len(raw) // frame_bytes if frame_bytes else 0
    if got_frames < nframes:
        r.error(f"truncated file: header says {nframes} frames, only {got_frames} present")
    r.duration_s = round(got_frames / rate, 3) if rate else 0.0
    if got_frames == 0:
        r.error("empty audio (no samples)")
        return r.finish()
    if r.duration_s < th.min_duration_s:
        r.error(f"too short: {r.duration_s:.2f} s < {th.min_duration_s} s")
    elif r.duration_s > th.max_duration_s:
        r.warn(f"very long: {r.duration_s:.1f} s > {th.max_duration_s} s (forgotten stop?)")
    if width != 2:
        return r.finish()  # level analysis is defined for 16-bit PCM only
    samples = np.frombuffer(raw[: got_frames * frame_bytes], dtype="<i2")
    if ch > 1:
        samples = samples.reshape(-1, ch)[:, 0]
    st = analyse_samples(samples, rate or 16000, th)
    r.silence_pct, r.clipping_pct = st["silence_pct"], st["clipping_pct"]
    r.peak_dbfs, r.speech_rms_dbfs = st["peak_dbfs"], st["speech_rms_dbfs"]
    if st["silence_pct"] / 100 > th.max_silence_fail:
        r.error(f"essentially silent: {st['silence_pct']}% of frames below {th.silence_dbfs} dBFS")
    elif st["silence_pct"] / 100 > th.max_silence_warn:
        r.warn(f"a lot of silence: {st['silence_pct']}% of frames")
    if st["clipping_pct"] / 100 > th.max_clip_fail:
        r.error(f"clipping: {st['clipping_pct']}% of samples at full scale (re-record with lower gain)")
    elif st["clipping_pct"] / 100 > th.max_clip_warn:
        r.warn(f"some clipping: {st['clipping_pct']}% of samples")
    if st["silence_pct"] < 100 and st["speech_rms_dbfs"] < th.min_speech_rms_dbfs:
        r.warn(f"speech is quiet: RMS {st['speech_rms_dbfs']} dBFS < {th.min_speech_rms_dbfs}")
    if st["peak_dbfs"] < th.min_peak_dbfs:
        r.warn(f"low peak level {st['peak_dbfs']} dBFS < {th.min_peak_dbfs} (raise gain / move closer)")
    if abs(st["dc"]) > th.max_dc_offset:
        r.warn(f"DC offset {st['dc']:.3f} of full scale")
    return r.finish()


def find_files(root: Path) -> list[Path]:
    if root.is_file():
        return [root]
    return sorted(p for p in root.rglob("*") if p.is_file() and not p.name.startswith(".")
                  and p.suffix.lower() in {".wav", ".wave", ".mp3", ".m4a", ".flac", ".ogg", ".webm"})


def check_session(root: Path, metadata: Path | None, script: Path | None, th: Thresholds,
                  allow_partial: bool = False) -> dict:
    root = Path(root)
    files = find_files(root)
    base = root if root.is_dir() else root.parent
    results = [check_file(p, base, th) for p in files]
    session_errors: list[str] = []
    session_warnings: list[str] = []

    # duplicates: identical content, and the same speaker/turn twice
    by_hash: dict[str, list[FileResult]] = {}
    by_key: dict[tuple[str, str], list[FileResult]] = {}
    for r in results:
        if r.sha256:
            by_hash.setdefault(r.sha256, []).append(r)
        if r.speaker_id:
            by_key.setdefault((r.speaker_id, r.turn), []).append(r)
    for group in by_hash.values():
        if len(group) > 1:
            for r in group:
                r.error("duplicate content: identical to " + ", ".join(o.file for o in group if o is not r))
    for (spk, turn), group in by_key.items():
        if len(group) > 1:
            session_errors.append(f"{spk} {turn} appears {len(group)} times: " + ", ".join(g.file for g in group))

    # metadata
    md_rows: list[dict] = []
    if metadata is None and (base / "metadata.csv").exists():
        metadata = base / "metadata.csv"
    if metadata is None:
        session_errors.append("no metadata.csv found (pass --metadata)")
    else:
        try:
            md_rows = read_metadata(metadata)
        except (OSError, ValueError) as e:
            session_errors.append(f"metadata unreadable: {e}")
    md_by_name: dict[str, dict] = {}
    for i, row in enumerate(md_rows, start=2):
        name = Path(row.get("file", "")).name
        if name in md_by_name:
            session_errors.append(f"metadata line {i}: second row for {name}")
        md_by_name[name] = row
        for e in validate_metadata_row(row):
            session_errors.append(f"metadata line {i} ({name or 'no file'}): {e}")
    present = {Path(r.file).name for r in results}
    speakers_in_scope = {r.speaker_id for r in results if r.speaker_id}
    if metadata is not None and md_rows:
        for r in results:
            row = md_by_name.get(Path(r.file).name)
            if row is None:
                r.error("no metadata row for this file")
                continue
            try:
                md_dur = float(row.get("duration_s") or "nan")
            except ValueError:
                md_dur = float("nan")
            if r.duration_s is not None and not math.isnan(md_dur) and abs(md_dur - r.duration_s) > th.duration_tolerance_s:
                r.warn(f"metadata duration {md_dur} s differs from file {r.duration_s} s")
            if row.get("recording_status") == "rehearsal":
                r.warn("rehearsal recording: not part of the test set")
        for name, row in md_by_name.items():
            spk = row.get("speaker_id", "")
            if name not in present and spk in speakers_in_scope and row.get("recording_status") == "recorded":
                session_errors.append(f"metadata lists {name} as recorded but the file is missing")

    # missing turns against the recording script
    expected: list[str] = []
    if script is not None:
        try:
            expected = load_script(script).turn_ids
        except (OSError, ValueError, KeyError) as e:
            session_errors.append(f"recording script unreadable: {e}")
    skipped = {(r.get("speaker_id"), r.get("turn")) for r in md_rows if r.get("recording_status") == "skipped"}
    per_speaker = {}
    for spk in sorted(speakers_in_scope):
        have = {r.turn for r in results if r.speaker_id == spk}
        missing = [t for t in expected if t not in have and (spk, t) not in skipped]
        extra = sorted(have - set(expected)) if expected else []
        per_speaker[spk] = {"turns_present": len(have), "turns_expected": len(expected),
                            "missing_turns": missing, "unexpected_turns": extra}
        if missing:
            msg = f"{spk}: missing turns {', '.join(missing)}"
            (session_warnings if allow_partial else session_errors).append(msg)
        if extra:
            session_warnings.append(f"{spk}: turns not in the script: {', '.join(extra)}")

    for r in results:  # errors added by the session-level checks must change the file status too
        r.finish()
    counts = {s: sum(1 for r in results if r.status == s) for s in ("PASS", "WARN", "FAIL")}
    if not results:
        session_errors.append(f"no audio files found under {root}")
    status = "FAIL" if (counts["FAIL"] or session_errors) else "WARN" if (counts["WARN"] or session_warnings) else "PASS"
    return {
        "tool": TOOL_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "input": root.name,
        "thresholds": asdict(th),
        "summary": {"files": len(results), **counts, "session_status": status,
                    "total_duration_s": round(sum(r.duration_s or 0 for r in results), 1),
                    "speakers": len(speakers_in_scope)},
        "speakers": per_speaker,
        "session_errors": session_errors,
        "session_warnings": session_warnings,
        "files": [asdict(r) for r in results],
    }


CSV_COLUMNS = ["file", "status", "speaker_id", "turn", "duration_s", "sample_rate", "channels", "sample_width_bits",
               "silence_pct", "clipping_pct", "peak_dbfs", "speech_rms_dbfs", "errors", "warnings"]


def write_reports(report: dict, out_dir: Path, formats: list[str], stem: str = "recording-check") -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    if "json" in formats:
        p = out_dir / f"{stem}.json"
        p.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        written.append(p)
    if "csv" in formats:
        p = out_dir / f"{stem}.csv"
        with p.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CSV_COLUMNS, extrasaction="ignore")
            w.writeheader()
            for r in report["files"]:
                w.writerow({**r, "errors": " | ".join(r["errors"]), "warnings": " | ".join(r["warnings"])})
        written.append(p)
    return written


def print_summary(report: dict) -> None:
    print(f"{'file':<28}{'status':<7}{'dur_s':>7}{'rate':>7}{'ch':>4}{'sil%':>7}{'clip%':>7}  problems")
    for r in report["files"]:
        probs = "; ".join(r["errors"] + r["warnings"])
        dur = f"{r['duration_s']:.1f}" if r["duration_s"] is not None else "-"
        sil = f"{r['silence_pct']:.0f}" if r["silence_pct"] is not None else "-"
        clip = f"{r['clipping_pct']:.2f}" if r["clipping_pct"] is not None else "-"
        print(f"{r['file'][:27]:<28}{r['status']:<7}{dur:>7}{r['sample_rate'] or '-':>7}{r['channels'] or '-':>4}"
              f"{sil:>7}{clip:>7}  {probs}")
    for e in report["session_errors"]:
        print(f"SESSION ERROR: {e}")
    for w in report["session_warnings"]:
        print(f"session warning: {w}")
    s = report["summary"]
    print(f"\n{s['files']} files · PASS {s['PASS']} · WARN {s['WARN']} · FAIL {s['FAIL']} · "
          f"{s['total_duration_s']} s · session status: {s['session_status']}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", type=Path, required=True, help="folder with spk-NNN/ subfolders (or one speaker folder / one file)")
    ap.add_argument("--metadata", type=Path, help="metadata.csv (default: <input>/metadata.csv)")
    ap.add_argument("--script", type=Path, default=SCRIPT_PATH, help="recording script JSON with the expected turns")
    ap.add_argument("--no-script", action="store_true", help="do not check for missing turns")
    ap.add_argument("--output", type=Path, help="folder for the reports (default: print only)")
    ap.add_argument("--format", nargs="+", choices=["json", "csv"], default=["json", "csv"])
    ap.add_argument("--report-name", default="recording-check")
    ap.add_argument("--thresholds", type=Path, help="JSON file overriding any threshold")
    ap.add_argument("--allow-partial", action="store_true", help="missing turns are warnings (session still in progress)")
    for name, fld in Thresholds.__dataclass_fields__.items():
        ap.add_argument(f"--{name.replace('_', '-')}", type=type(fld.default), dest=f"th_{name}", default=None)
    a = ap.parse_args(argv)
    try:
        th = Thresholds.from_file(a.thresholds) if a.thresholds else Thresholds()
    except (OSError, ValueError, TypeError) as e:
        print(f"error: thresholds: {e}", file=sys.stderr)
        return 2
    for name in Thresholds.__dataclass_fields__:
        v = getattr(a, f"th_{name}")
        if v is not None:
            setattr(th, name, v)
    if not a.input.exists():
        print(f"error: {a.input} does not exist", file=sys.stderr)
        return 2
    report = check_session(a.input, a.metadata, None if a.no_script else a.script, th, a.allow_partial)
    print_summary(report)
    if a.output:
        for p in write_reports(report, a.output, a.format, a.report_name):
            print(f"report: {p}")
    return 1 if report["summary"]["session_status"] == "FAIL" else 0


if __name__ == "__main__":
    from speech_common import utf8_console

    utf8_console()
    raise SystemExit(main())
