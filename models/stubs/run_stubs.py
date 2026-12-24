"""Start the Team 1 stubs with one command, or check that they answer.

    python models/stubs/run_stubs.py            # chat on 8000, speech on 9000, then a startup check; Ctrl+C stops
    python models/stubs/run_stubs.py --check    # only check stubs that are already running (exit code 0 = all OK)
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import threading
import wave
from http.server import ThreadingHTTPServer
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE / "speech"), str(ROOT / "platform" / "serving")]
import mock_speech  # noqa: E402
import mock_vllm  # noqa: E402

CHAT_REQUEST = HERE / "chat" / "request.json"
TTS_REQUEST = HERE / "speech" / "tts-request.json"


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def check(chat_url: str, speech_url: str, timeout: float = 5.0) -> list[tuple[str, bool, str]]:
    """[(name, ok, detail)] for every endpoint the agent needs."""

    def health(url):
        requests.get(f"{url}/health", timeout=timeout).raise_for_status()
        return "HTTP 200"

    def chat():
        r = requests.post(f"{chat_url}/v1/chat/completions", json=_load(CHAT_REQUEST), timeout=timeout)
        r.raise_for_status()
        assert r.json()["choices"][0]["message"]["content"], "empty reply"
        return "reply received"

    def asr():
        r = requests.post(f"{speech_url}/v1/audio/transcriptions", data={"model": mock_speech.ASR_MODEL},
                          files={"file": ("answer-1.wav", mock_speech.synthetic_wav(), "audio/wav")}, timeout=timeout)
        r.raise_for_status()
        assert r.json()["text"] == mock_speech.TRANSCRIPTS["answer-1.wav"][0], "unexpected transcript"
        return "fixed transcript received"

    def tts():
        r = requests.post(f"{speech_url}/v1/audio/speech", json=_load(TTS_REQUEST), timeout=timeout)
        r.raise_for_status()
        with wave.open(io.BytesIO(r.content), "rb") as w:
            return f"WAV {w.getframerate()} Hz, {w.getnframes() / w.getframerate():.1f} s"

    results = []
    for name, fn in [("chat health", lambda: health(chat_url)), ("speech health", lambda: health(speech_url)),
                     ("chat", chat), ("recognition", asr), ("voice", tts)]:
        try:
            results.append((name, True, fn()))
        except (requests.RequestException, AssertionError, KeyError, IndexError, ValueError, wave.Error, EOFError) as e:
            results.append((name, False, f"{type(e).__name__}: {e}"))
    return results


def report(results) -> int:
    for name, ok, detail in results:
        print(f"{'OK  ' if ok else 'FAIL'} {name:<14} {detail}", flush=True)
    failed = sum(not ok for _, ok, _ in results)
    print(f"{len(results) - failed}/{len(results)} checks passed (stubs only: no real model was called)", flush=True)
    return 1 if failed else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1", help="address to listen on, or to check")
    ap.add_argument("--chat-port", type=int, default=8000)
    ap.add_argument("--speech-port", type=int, default=9000)
    ap.add_argument("--check", action="store_true", help="do not start anything, only check")
    a = ap.parse_args(argv)
    probe = "127.0.0.1" if a.host == "0.0.0.0" else a.host
    urls = f"http://{probe}:{a.chat_port}", f"http://{probe}:{a.speech_port}"
    if a.check:
        return report(check(*urls))
    servers = []
    try:
        for port, handler in [(a.chat_port, mock_vllm.Handler), (a.speech_port, mock_speech.Handler)]:
            servers.append(ThreadingHTTPServer((a.host, port), handler))
            threading.Thread(target=servers[-1].serve_forever, daemon=True).start()
        print(f"chat   {urls[0]}/v1\nspeech {urls[1]}/v1", flush=True)
        code = report(check(*urls))
        if code:
            return code
        print("Ctrl+C to stop", flush=True)
        threading.Event().wait()
    except KeyboardInterrupt:
        return 0
    except OSError as e:
        print(f"FAIL cannot start: {e} (is the port already in use?)", file=sys.stderr)
        return 1
    finally:
        for s in servers:
            s.shutdown()
            s.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
