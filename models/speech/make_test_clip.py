"""Create a silent 16 kHz mono 16-bit WAV + metadata.csv to rehearse the smoke test
on a laptop before the real clips exist. Writes to .local-clips/ (git-ignored)."""
import argparse
import wave
from pathlib import Path


def write_silence(path: Path, seconds: float = 2.0, rate: int = 16000) -> None:
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"\x00\x00" * int(seconds * rate))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", type=Path, default=Path(__file__).resolve().parents[2] / ".local-clips")
    a = ap.parse_args()
    a.dir.mkdir(parents=True, exist_ok=True)
    write_silence(a.dir / "clip01.wav")
    (a.dir / "metadata.csv").write_text("file,speaker_ref,reference\nclip01.wav,SPK-00,صمت\n", encoding="utf-8")
    print(f"rehearsal clip in {a.dir}")
