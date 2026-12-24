"""Stand-alone microphone check (Student 2, Week 2 microphone fix). Records nothing to disk by default.

    python models/speech/mic_check.py --list-devices          # table of inputs, 16 kHz support, recommendation
    python models/speech/mic_check.py --device 3              # 5 s check on device 3: level verdict and advice
    python models/speech/mic_check.py --device 3 --save-wav C:/speech-rehearsal/mic-check.wav   # operator only

Run it on the recording laptop before any session (and before the Week 1 carry-over clips) to prove that:
1. the chosen device opens (directly at 16 kHz, or at its own rate with resampling to 16 kHz), and
2. the speech level reaches the protocol window (peaks -12 to -6 dBFS).

Only the operator's own voice may be used here: no participant is recorded without consent and the DPO gate,
which live in record_session.py. --save-wav refuses a path inside a Git repository.

Exit codes: 0 OK or LOW · 1 TOO QUIET / TOO LOUD / NO SIGNAL · 5 no usable device or PortAudio missing.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audio_input import level_verdict  # noqa: E402
from check_recordings import Thresholds, analyse_samples  # noqa: E402
from speech_common import inside_git_repo  # noqa: E402

RATE = 16000


def run(argv=None, recorder_factory=None, say=print) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--device", help="input device index or name (see --list-devices); default = system input")
    ap.add_argument("--seconds", type=float, default=5.0)
    ap.add_argument("--list-devices", action="store_true")
    ap.add_argument("--save-wav", type=Path, help="keep the check as a 16 kHz WAV (operator's own voice only)")
    ap.add_argument("--json", action="store_true", help="print the result as JSON as well")
    ap.add_argument("--countdown", type=int, default=3, help="seconds of countdown before recording starts")
    a = ap.parse_args(argv)

    from record_session import SoundDeviceRecorder, write_wav  # imported here so tests can inject a recorder

    if a.list_devices:
        try:
            say(SoundDeviceRecorder.list_devices())
            return 0
        except RuntimeError as e:
            say(f"ERROR: {e}")
            return 5
    if a.save_wav and inside_git_repo(a.save_wav.parent):
        say("REFUSED: --save-wav points inside a Git repository; audio never goes into Git.")
        return 2
    dev = int(a.device) if a.device and a.device.isdigit() else a.device
    try:
        rec = (recorder_factory or SoundDeviceRecorder)(dev)
    except RuntimeError as e:
        say(f"ERROR: {e}")
        return 5
    plan = getattr(rec, "plan", None)
    if plan is not None:
        say(f"input: {plan.describe()}")
    say("Get ready to read, in a normal voice: «النهارده هنتكلم عن الذكاء الاصطناعي والبحث والتعلم الآلي»")
    for n in range(a.countdown, 0, -1):
        say(f"  {n}...")
        time.sleep(1)
    say(f"SPEAK NOW - recording {a.seconds:.0f} s")
    try:
        samples = rec.record_seconds(a.seconds)
    except RuntimeError as e:
        say(f"ERROR: {e}")
        return 5
    th = Thresholds()
    s = analyse_samples(samples, RATE, th)
    verdict, advice = level_verdict(s, th.max_clip_warn)
    say(f"peak {s['peak_dbfs']} dBFS (target -12 to -6) · speech RMS {s['speech_rms_dbfs']} dBFS · "
        f"silence {s['silence_pct']}% · clipping {s['clipping_pct']}% -> {verdict}")
    for line in advice:
        say(f"  - {line}")
    if a.save_wav:
        write_wav(a.save_wav, samples)
        say(f"saved {a.save_wav} (16 kHz mono 16-bit)")
    if a.json:
        say(json.dumps({"verdict": verdict, "capture": plan.describe() if plan else None,
                        **{k: v for k, v in s.items() if k != "dc"}}, ensure_ascii=False))
    return 0 if verdict in {"OK", "LOW"} else 1


if __name__ == "__main__":
    from speech_common import utf8_console

    utf8_console()
    raise SystemExit(run())
