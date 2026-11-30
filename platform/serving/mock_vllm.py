"""A tiny fake vLLM (OpenAI-compatible) server for rehearsing on a laptop and for tests.

    python platform/serving/mock_vllm.py --port 8000
Implements GET /health, GET /v1/models, POST /v1/chat/completions (stream and non-stream).
It is NOT a model: it always answers with a fixed Arabic sentence.
"""
from __future__ import annotations

import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODEL_ID = "mock/arabic-examiner"
REPLY = "أهلًا بيك! خلينا نبدأ بسؤال: إمتى يكون بحث A* بيلاقي أقصر مسار؟"


class Handler(BaseHTTPRequestHandler):
    token_delay_s = 0.005

    def log_message(self, *args):  # keep test output quiet
        pass

    def _json(self, code: int, obj: dict) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Length", "0")
            self.end_headers()
        elif self.path == "/v1/models":
            self._json(200, {"object": "list", "data": [{"id": MODEL_ID, "object": "model", "max_model_len": 32768}]})
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/v1/chat/completions":
            return self._json(404, {"error": "not found"})
        req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if req.get("model") != MODEL_ID:
            return self._json(404, {"error": {"message": f"model {req.get('model')} does not exist"}})
        words = REPLY.split(" ")
        if not req.get("stream"):
            return self._json(200, {"id": "cmpl-mock", "object": "chat.completion", "model": MODEL_ID,
                                    "choices": [{"index": 0, "message": {"role": "assistant", "content": REPLY}, "finish_reason": "stop"}],
                                    "usage": {"prompt_tokens": 20, "completion_tokens": len(words), "total_tokens": 20 + len(words)}})
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for i, w in enumerate(words):
            time.sleep(self.token_delay_s)
            chunk = {"id": "cmpl-mock", "object": "chat.completion.chunk", "model": MODEL_ID,
                     "choices": [{"index": 0, "delta": {"content": (" " if i else "") + w}, "finish_reason": None}]}
            self.wfile.write(f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n".encode())
            self.wfile.flush()
        if (req.get("stream_options") or {}).get("include_usage"):
            usage = {"id": "cmpl-mock", "object": "chat.completion.chunk", "model": MODEL_ID, "choices": [],
                     "usage": {"prompt_tokens": 20, "completion_tokens": len(words), "total_tokens": 20 + len(words)}}
            self.wfile.write(f"data: {json.dumps(usage)}\n\n".encode())
        self.wfile.write(b"data: [DONE]\n\n")
        self.wfile.flush()


def start_in_thread(port: int = 0) -> tuple[ThreadingHTTPServer, str]:
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()
    print(f"mock vLLM on http://{a.host}:{a.port}  model={MODEL_ID}")
    ThreadingHTTPServer((a.host, a.port), Handler).serve_forever()
