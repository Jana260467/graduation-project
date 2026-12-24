"""Fixed-response speech recognition (ASR) and voice (TTS) server for integration tests. NOT a model.

    python models/stubs/speech/mock_speech.py --port 9000

GET  /health                    200 {"status": "ok", ...}
GET  /v1/models                 the two stub model names
POST /v1/audio/transcriptions   multipart: file (WAV), model  -> fixed transcript (JSON)
POST /v1/audio/speech           JSON: model, input            -> a quiet synthetic tone (WAV)

The transcript depends only on the uploaded file NAME (see TRANSCRIPTS), never on the sound. Nothing is stored
or logged. Use synthetic audio only. To test failure handling, send the header `X-Stub-Error: 503` (any 4xx/5xx).
"""
from __future__ import annotations

import argparse
import array
import io
import json
import math
import sys
import threading
import wave
from email.parser import BytesParser
from email.policy import HTTP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ASR_MODEL = "stub/arabic-asr"
TTS_MODEL = "stub/arabic-tts"
ASR_VERSION = "stub-asr@0.1.0"
TTS_VERSION = "stub-tts@0.1.0"
TTS_RATE = 24000
MAX_BODY = 25 * 1024 * 1024
MAX_INPUT_CHARS = 2000

# Same words as the synthetic student turns in contracts/examples/session_record.v0.example.json
TRANSCRIPTS = {
    "answer-1.wav": ("مانهاتن دايما اكبر من او تساوي عدد البلاطات الغلط وكلهم مقبولين", 0.88),
    "answer-2.wav": ("بيوسع عقد أقل لان التقدير أقرب للتكلفة الحقيقية", 0.91),
    "low-confidence.wav": ("بيوسع عقد أقل", 0.35),
    "silence.wav": ("", None),
}
DEFAULT_FILE = "answer-1.wav"


class BadRequest(ValueError):
    pass


def synthetic_wav(seconds: float = 1.0, rate: int = 16000, freq: float = 440.0) -> bytes:
    """A quiet sine tone as 16-bit mono WAV: test input and stub voice output. No human voice."""
    n = int(seconds * rate)
    samples = array.array("h", (int(1600 * math.sin(2 * math.pi * freq * i / rate)) for i in range(n)))
    if sys.byteorder == "big":
        samples.byteswap()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())
    return buf.getvalue()


def parse_multipart(content_type: str, body: bytes) -> dict[str, tuple[str | None, bytes]]:
    """{field name: (file name or None, bytes)}"""
    if not content_type.lower().startswith("multipart/form-data"):
        raise BadRequest("expected multipart/form-data with fields 'file' and 'model'")
    msg = BytesParser(policy=HTTP).parsebytes(b"Content-Type: " + content_type.encode("latin-1") + b"\r\n\r\n" + body)
    if not msg.is_multipart():
        raise BadRequest("malformed multipart body")
    out = {}
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        if name:
            out[name] = (part.get_filename(), part.get_payload(decode=True) or b"")
    return out


def transcription(filename: str | None, wav: bytes) -> dict:
    try:
        with wave.open(io.BytesIO(wav), "rb") as w:
            duration = w.getnframes() / w.getframerate()
    except (wave.Error, EOFError, ZeroDivisionError) as e:
        raise BadRequest(f"'file' is not a readable WAV: {e}") from e
    text, conf = TRANSCRIPTS.get(filename or "", TRANSCRIPTS[DEFAULT_FILE])
    duration = round(duration, 3)
    segments = [{"id": 0, "start": 0.0, "end": duration, "text": text}] if text else []
    return {"task": "transcribe", "language": "ar", "duration": duration, "text": text, "segments": segments,
            "asr_confidence": conf, "asr_version": ASR_VERSION}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # request details are never logged
        pass

    def _send(self, code: int, body: bytes, ctype: str, **headers) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Stub", "true")
        for k, v in headers.items():
            self.send_header(k.replace("_", "-"), v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj: dict) -> None:
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _error(self, code: int, message: str) -> None:
        self._json(code, {"error": {"message": message, "code": code}})

    def do_GET(self):
        if self.path == "/health":
            self._json(200, {"status": "ok", "stub": True, "asr_version": ASR_VERSION, "tts_version": TTS_VERSION})
        elif self.path == "/v1/models":
            self._json(200, {"object": "list", "data": [{"id": m, "object": "model"} for m in (ASR_MODEL, TTS_MODEL)]})
        else:
            self._error(404, "not found")

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            length = -1
        if not 0 <= length <= MAX_BODY:
            self.close_connection = True
            return self._error(413, f"body must be at most {MAX_BODY} bytes")
        body = self.rfile.read(length)
        forced = self.headers.get("X-Stub-Error", "")
        if forced.isdigit() and 400 <= int(forced) <= 599:
            return self._error(int(forced), "forced by X-Stub-Error")
        try:
            if self.path == "/v1/audio/transcriptions":
                return self._asr(body)
            if self.path == "/v1/audio/speech":
                return self._tts(body)
        except BadRequest as e:
            return self._error(400, str(e))
        self._error(404, "not found")

    def _asr(self, body: bytes) -> None:
        form = parse_multipart(self.headers.get("Content-Type", ""), body)
        if "file" not in form:
            raise BadRequest("missing field 'file'")
        model = form.get("model", (None, b""))[1].decode("utf-8", "replace").strip()
        if model != ASR_MODEL:
            return self._error(404, f"model {model!r} does not exist")
        self._json(200, transcription(*form["file"]))

    def _tts(self, body: bytes) -> None:
        try:
            req = json.loads(body)
        except ValueError as e:
            raise BadRequest(f"body is not JSON: {e}") from e
        if not isinstance(req, dict):
            raise BadRequest("body must be a JSON object")
        if req.get("model") != TTS_MODEL:
            return self._error(404, f"model {req.get('model')!r} does not exist")
        text = req.get("input")
        if not isinstance(text, str) or not text.strip():
            raise BadRequest("'input' must be non-empty text")
        if len(text) > MAX_INPUT_CHARS:
            raise BadRequest(f"'input' is longer than {MAX_INPUT_CHARS} characters")
        if req.get("response_format", "wav") != "wav":
            raise BadRequest("the stub only returns response_format 'wav'")
        self._send(200, synthetic_wav(1.0, TTS_RATE), "audio/wav", X_TTS_Version=TTS_VERSION)


def start_in_thread(port: int = 0) -> tuple[ThreadingHTTPServer, str]:
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=9000)
    a = ap.parse_args()
    print(f"speech stub on http://{a.host}:{a.port}  models={ASR_MODEL}, {TTS_MODEL}", flush=True)
    ThreadingHTTPServer((a.host, a.port), Handler).serve_forever()
