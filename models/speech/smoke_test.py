"""Speech evaluation (Student 2): transcribe Arabic clips with faster-whisper and score WER with jiwer.

Week 1 used it as a smoke test on 3 clips; Week 2 extends it to the speech test set:
per-clip errors (substitutions / deletions / insertions), processing time, configurable Arabic
normalisation, missing references handled, JSON + CSV output, GPU with CPU int8 fallback.

The clips and metadata.csv live ON SITE ONLY (never in Git):
    metadata.csv  needs columns file,reference (speaker_id or speaker_ref optional; reference may be empty)

    python models/speech/smoke_test.py --clips /data/speech/week1 --out eval/results/speech-smoke-spark2.json
    python models/speech/smoke_test.py --clips /data/speech/raw --device auto --csv eval/results/speech-week2.csv

Privacy: only scores are written. Hypothesis transcripts are written only with --save-hypotheses DIR,
and that folder must be outside the Git repository (they may contain what a participant said).
References are read, never modified.
"""
from __future__ import annotations

import argparse
import csv
import json
import platform as _platform
import socket
import sys
import time
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "eval"))
sys.path.insert(0, str(HERE))
from harness.results import add_metric, new_results, write_results  # noqa: E402
from harness.text_norm import DEFAULT_NORM, NormConfig, drop_unclear_marks, normalize_arabic  # noqa: E402

DEFAULT_MODEL = "large-v3"
CSV_COLUMNS = ["file", "speaker_id", "audio_s", "processing_s", "rtf", "wer", "ref_words", "substitutions",
               "deletions", "insertions", "status", "error", "format_warnings"]


def wav_duration_s(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def read_wav_float(path: Path):
    """16-bit PCM WAV -> float32 mono in [-1, 1] at 16 kHz, the input faster-whisper expects as an array.
    A file at another rate is resampled; stereo is reduced to its first channel."""
    import numpy as np

    with wave.open(str(path), "rb") as w:
        if w.getsampwidth() != 2:
            raise wave.Error(f"{w.getsampwidth() * 8}-bit audio: only 16-bit PCM is supported")
        rate, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
    if ch > 1:
        x = x.reshape(-1, ch)[:, 0]
    if rate != 16000:
        from audio_input import resample_to

        x = resample_to(x, rate, 16000)
    return x.astype(np.float32) / 32768.0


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
    with (clips_dir / "metadata.csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if "file" not in (reader.fieldnames or []):
            raise ValueError("metadata.csv needs a 'file' column (and 'reference' for WER)")
        rows = list(reader)
    for r in rows:
        r.setdefault("reference", "")
        r["reference"] = r["reference"] or ""
    return rows


def word_errors(reference: str, hypothesis: str, norm: NormConfig = DEFAULT_NORM) -> dict:
    """Edit operations between one normalised reference and hypothesis (jiwer when available)."""
    ref = normalize_arabic(drop_unclear_marks(reference), norm)
    hyp = normalize_arabic(hypothesis, norm)
    n_ref = len(ref.split())
    if n_ref == 0:
        return {"ref_words": 0, "substitutions": None, "deletions": None, "insertions": None, "wer": None}
    try:
        import jiwer

        o = jiwer.process_words(ref, hyp)
        s, d, i = o.substitutions, o.deletions, o.insertions
    except ImportError:  # pragma: no cover - fallback without jiwer
        s, d, i = _ops(ref.split(), hyp.split())
    return {"ref_words": n_ref, "substitutions": s, "deletions": d, "insertions": i,
            "wer": round((s + d + i) / n_ref, 4)}


def _ops(r: list[str], h: list[str]) -> tuple[int, int, int]:  # pragma: no cover - only without jiwer
    dp = [[(j, 0, 0, j) for j in range(len(h) + 1)]]
    for a in range(1, len(r) + 1):
        row = [(a, 0, a, 0)]
        for b in range(1, len(h) + 1):
            c = [(dp[a - 1][b - 1][0] + (r[a - 1] != h[b - 1]), dp[a - 1][b - 1], r[a - 1] != h[b - 1], 0, 0),
                 (dp[a - 1][b][0] + 1, dp[a - 1][b], 0, 1, 0), (row[b - 1][0] + 1, row[b - 1], 0, 0, 1)]
            cost, prev, ds, dd, di = min(c, key=lambda x: x[0])
            row.append((cost, prev[1] + ds, prev[2] + dd, prev[3] + di))
        dp.append(row)
    _, s, d, i = dp[-1][-1]
    return s, d, i


class WhisperTranscriber:
    """faster-whisper wrapper. device='auto' tries CUDA float16 and falls back to CPU int8."""

    def __init__(self, model: str = DEFAULT_MODEL, device: str = "cpu", compute_type: str = "int8", threads: int = 0,
                 language: str = "ar", beam_size: int = 5):
        from faster_whisper import WhisperModel  # imported here so tests run without it
        import faster_whisper

        attempts = [("cuda", "float16"), ("cpu", "int8")] if device == "auto" else [(device, compute_type)]
        last = None
        for dev, ct in attempts:
            try:
                self.model = WhisperModel(model, device=dev, compute_type=ct, cpu_threads=threads)
                self.device, self.compute_type = dev, ct
                break
            except (RuntimeError, ValueError) as e:  # no CUDA, unsupported compute type...
                last = e
        else:
            raise RuntimeError(f"could not load {model}: {last}")
        self.language, self.beam_size = language, beam_size
        self.version = f"faster-whisper-{model}@{faster_whisper.__version__}-{self.device}-{self.compute_type}"

    def __call__(self, path: Path) -> str:
        # Decode the protocol WAV ourselves and pass samples: faster-whisper's own decoder calls
        # av.open(..., metadata_errors=...), which PyAV 15+ rejects ("TypeError: open() got an unexpected keyword
        # argument 'metadata_errors'"; seen on the Week 1 laptop, 21 Dec 2026).
        segments, _info = self.model.transcribe(read_wav_float(path), language=self.language,
                                                beam_size=self.beam_size, vad_filter=True)
        return " ".join(s.text.strip() for s in segments).strip()


def run(clips_dir: Path, transcriber, asr_version: str, norm: NormConfig = DEFAULT_NORM,
        hypotheses_dir: Path | None = None) -> dict:
    """Transcribe every clip in metadata.csv and score it. A bad clip is reported, not fatal."""
    clips_dir = Path(clips_dir)
    rows = read_metadata(clips_dir)
    res = new_results("speech_smoke_test", subject={"asr_version": asr_version},
                      environment={"host": socket.gethostname(), "machine": _platform.machine(),
                                   "os": _platform.system(), "python": _platform.python_version()})
    res["normalisation"] = norm.as_dict()
    refs, hyps, total_audio, total_proc = [], [], 0.0, 0.0
    hyp_out = {}
    print(f"{'clip':<24}{'audio_s':>9}{'proc_s':>9}{'RTF':>7}{'WER':>8}  S/D/I")
    for r in rows:
        path = clips_dir / r["file"]
        item = {"file": r["file"], "speaker_id": r.get("speaker_id") or r.get("speaker_ref", ""),
                "audio_s": None, "processing_s": None, "rtf": None, "wer": None, "ref_words": 0,
                "substitutions": None, "deletions": None, "insertions": None,
                "status": "ok", "error": "", "format_warnings": []}
        try:
            dur = wav_duration_s(path)
            item["format_warnings"] = check_wav_format(path)
            t0 = time.perf_counter()
            hyp = transcriber(path)
            proc = time.perf_counter() - t0
        except FileNotFoundError:
            item.update(status="error", error="file not found")
        except (wave.Error, EOFError) as e:
            item.update(status="error", error=f"unreadable WAV: {e}")
        except Exception as e:  # noqa: BLE001 - an ASR failure on one clip must not stop the run
            item.update(status="error", error=f"transcription failed: {type(e).__name__}: {e}")
        else:
            item.update(audio_s=round(dur, 2), processing_s=round(proc, 2),
                        rtf=round(proc / dur, 3) if dur > 0 else None)
            total_audio += dur
            total_proc += proc
            hyp_out[r["file"]] = hyp
            ref = r["reference"]
            if not normalize_arabic(drop_unclear_marks(ref), norm):
                item["status"] = "no_reference"
            else:
                item.update(word_errors(ref, hyp, norm))
                refs.append(drop_unclear_marks(ref))
                hyps.append(hyp)
        res["items"].append(item)
        w = f"{item['wer']:.1%}" if item["wer"] is not None else "-"
        sdi = (f"{item['substitutions']}/{item['deletions']}/{item['insertions']}"
               if item["substitutions"] is not None else item["status"])
        a = f"{item['audio_s']:.1f}" if item["audio_s"] is not None else "-"
        p = f"{item['processing_s']:.1f}" if item["processing_s"] is not None else "-"
        rtf = f"{item['rtf']:.2f}" if item["rtf"] is not None else "-"
        print(f"{r['file'][:23]:<24}{a:>9}{p:>9}{rtf:>7}{w:>8}  {sdi} {item['error']}")
    n_err = sum(1 for i in res["items"] if i["status"] == "error")
    n_noref = sum(1 for i in res["items"] if i["status"] == "no_reference")
    if refs:
        overall = _corpus_wer(refs, hyps, norm)
        add_metric(res, "wer", round(overall, 4), "ratio", n_clips=len(refs))
        print(f"{'ALL (with reference)':<24}{total_audio:>9.1f}{total_proc:>9.1f}"
              f"{(total_proc / total_audio if total_audio else 0):>7.2f}{overall:>8.1%}")
    else:
        print("no clip has a reference transcript: WER not computed")
    add_metric(res, "audio_duration", round(total_audio, 2), "s")
    add_metric(res, "processing_time", round(total_proc, 2), "s")
    if total_audio > 0:
        add_metric(res, "real_time_factor", round(total_proc / total_audio, 3), "x")
    add_metric(res, "clips_failed", n_err, "count")
    add_metric(res, "clips_without_reference", n_noref, "count")
    if hypotheses_dir is not None:
        _save_hypotheses(hyp_out, hypotheses_dir)
    return res


def _corpus_wer(refs: list[str], hyps: list[str], norm: NormConfig) -> float:
    """Corpus WER = all edit operations / all reference words (same definition as jiwer)."""
    ops = [word_errors(r, h, norm) for r, h in zip(refs, hyps)]
    return sum(o["substitutions"] + o["deletions"] + o["insertions"] for o in ops) / sum(o["ref_words"] for o in ops)


def _save_hypotheses(hyps: dict, out_dir: Path) -> None:
    from speech_common import inside_git_repo

    if inside_git_repo(out_dir):
        raise SystemExit(f"refusing to save transcripts inside a Git repository: {out_dir}")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "hypotheses.json").write_text(json.dumps(hyps, ensure_ascii=False, indent=2), encoding="utf-8")


def write_csv(res: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        w.writeheader()
        for it in res["items"]:
            w.writerow({**it, "format_warnings": " | ".join(it["format_warnings"])})


def norm_from_args(a) -> NormConfig:
    cfg = {}
    if a.norm_config:
        cfg.update(json.loads(Path(a.norm_config).read_text(encoding="utf-8")))
    for flag in a.norm_off or []:
        cfg[flag] = False
    return NormConfig(**cfg)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--clips", type=Path, required=True, help="on-site folder with metadata.csv and WAV clips")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--device", default="cpu", help="cpu, cuda or auto (CUDA float16, else CPU int8)")
    ap.add_argument("--compute-type", default="int8")
    ap.add_argument("--threads", type=int, default=0)
    ap.add_argument("--language", default="ar")
    ap.add_argument("--out", type=Path, default=Path("eval/results/speech-smoke.json"))
    ap.add_argument("--csv", type=Path, help="also write a per-clip CSV")
    ap.add_argument("--norm-config", type=Path, help="JSON with NormConfig fields (see eval/harness/text_norm.py)")
    ap.add_argument("--norm-off", nargs="*", choices=list(NormConfig.__dataclass_fields__),
                    help="switch normalisation steps off, e.g. --norm-off ta_marbuta_to_ha")
    ap.add_argument("--save-hypotheses", type=Path, help="on-site folder (outside Git) for the ASR transcripts")
    a = ap.parse_args(argv)
    if not (a.clips / "metadata.csv").exists():
        print(f"error: {a.clips / 'metadata.csv'} not found", file=sys.stderr)
        return 2
    norm = norm_from_args(a)
    tr = WhisperTranscriber(a.model, a.device, a.compute_type, a.threads, a.language)
    res = run(a.clips, tr, tr.version, norm, a.save_hypotheses)
    write_results(res, a.out)
    if a.csv:
        write_csv(res, a.csv)
    print(f"\nASR version for contract #5 (asr_version): {tr.version}")
    print(f"results written to {a.out}" + (f" and {a.csv}" if a.csv else "") + " (scores only, no transcripts)")
    return 0


if __name__ == "__main__":
    from speech_common import utf8_console

    utf8_console()
    raise SystemExit(main())
