"""Speech smoke test (Student 2): transcribe Egyptian Arabic clips with faster-whisper
large-v3 on the CPU (int8) and print WER and duration for each clip.

The clips and metadata.csv live ON SITE ONLY (never in Git), e.g. /data/speech/week1/:
    metadata.csv  columns: file,speaker_ref,reference      (reference = typed transcript)
    clip01.wav ...                                          (16 kHz mono 16-bit WAV)

    python models/speech/smoke_test.py --clips /data/speech/week1 \
        --out eval/results/speech-smoke-spark2.json
"""
from __future__ import annotations

import argparse
import csv
import platform as _platform
import socket
import sys
import time
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "eval"))
from harness.metrics import wer  # noqa: E402
from harness.results import add_metric, new_results, write_results  # noqa: E402

DEFAULT_MODEL = "large-v3"


def wav_duration_s(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def check_wav_format(path: Path) -> list[str]:
    """Return warnings if a clip is not 16 kHz mono 16-bit (the recording protocol format)."""
    with wave.open(str(path), "rb") as w:
        warns = []
        if w.getframerate() != 16000:
            warns.append(f"sample rate {w.getframerate()} != 16000")
        if w.getnchannels() != 1:
            warns.append(f"{w.getnchannels()} channels != mono")
        if w.getsampwidth() != 2:
            warns.append(f"{8 * w.getsampwidth()}-bit != 16-bit")
        return warns


def read_metadata(clips_dir: Path) -> list[dict]:
    with (clips_dir / "metadata.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if not {"file", "reference"} <= r.keys():
            raise ValueError("metadata.csv needs columns: file,reference (speaker_ref optional)")
    return rows


class WhisperTranscriber:
    def __init__(self, model: str = DEFAULT_MODEL, device: str = "cpu", compute_type: str = "int8", threads: int = 0):
        from faster_whisper import WhisperModel  # imported here so tests run without it
        import faster_whisper

        self.version = f"faster-whisper-{model}@{faster_whisper.__version__}-{compute_type}"
        self.model = WhisperModel(model, device=device, compute_type=compute_type, cpu_threads=threads)

    def __call__(self, path: Path) -> str:
        segments, _info = self.model.transcribe(str(path), language="ar", beam_size=5, vad_filter=True)
        return " ".join(s.text.strip() for s in segments).strip()


def run(clips_dir: Path, transcriber, asr_version: str) -> dict:
    rows = read_metadata(clips_dir)
    res = new_results("speech_smoke_test", subject={"asr_version": asr_version},
                      environment={"host": socket.gethostname(), "machine": _platform.machine(),
                                   "python": _platform.python_version()})
    refs, hyps, total_audio, total_proc = [], [], 0.0, 0.0
    print(f"{'clip':<16}{'audio_s':>9}{'proc_s':>9}{'RTF':>7}{'WER':>8}")
    for r in rows:
        path = clips_dir / r["file"]
        dur = wav_duration_s(path)
        t0 = time.perf_counter()
        hyp = transcriber(path)
        proc = time.perf_counter() - t0
        clip_wer = wer([r["reference"]], [hyp])
        refs.append(r["reference"])
        hyps.append(hyp)
        total_audio += dur
        total_proc += proc
        print(f"{r['file']:<16}{dur:>9.1f}{proc:>9.1f}{proc / dur:>7.2f}{clip_wer:>8.1%}")
        res["items"].append({"file": r["file"], "speaker_ref": r.get("speaker_ref", ""), "audio_s": round(dur, 2),
                             "processing_s": round(proc, 2), "wer": round(clip_wer, 4),
                             "format_warnings": check_wav_format(path)})
    overall = wer(refs, hyps)
    print(f"{'ALL':<16}{total_audio:>9.1f}{total_proc:>9.1f}{total_proc / total_audio:>7.2f}{overall:>8.1%}")
    add_metric(res, "wer", round(overall, 4), "ratio", n_clips=len(rows))
    add_metric(res, "audio_duration", round(total_audio, 2), "s")
    add_metric(res, "processing_time", round(total_proc, 2), "s")
    add_metric(res, "real_time_factor", round(total_proc / total_audio, 3), "x")
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clips", type=Path, required=True, help="on-site folder with metadata.csv and WAV clips")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--compute-type", default="int8")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--out", type=Path, default=Path("eval/results/speech-smoke.json"))
    args = ap.parse_args(argv)
    tr = WhisperTranscriber(args.model, args.device, args.compute_type, args.threads)
    res = run(args.clips, tr, tr.version)
    write_results(res, args.out)
    print(f"\nASR version for contract #5 (asr_version): {tr.version}")
    print(f"results written to {args.out}  (transcripts are NOT saved, only scores)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
