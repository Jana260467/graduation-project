"""Exit-item acceptance in code: stopping a service gives exactly one alert after two failed checks."""
import json
import socket
import sys
import threading
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import healthcheck as hc  # noqa: E402


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *a):
        pass


def start_server():
    srv = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def write_cfg(tmp_path, port):
    cfg = {"timeout_s": 1, "targets": [{"name": "vllm", "type": "http", "url": f"http://127.0.0.1:{port}/health"},
                                       {"name": "pg", "type": "tcp", "host": "127.0.0.1", "port": port}]}
    p = tmp_path / "health.json"
    p.write_text(json.dumps(cfg))
    return p


def test_one_alert_after_two_failures_then_one_recovery(tmp_path):
    srv = start_server()
    port = srv.server_address[1]
    cfg, state = write_cfg(tmp_path, port), tmp_path / "state"
    sent = []
    alert = lambda msg, c, d: sent.append(msg) or "test"  # noqa: E731
    t0 = datetime(2027, 1, 13, 10, 0, tzinfo=timezone.utc)
    minute = lambda i: t0 + timedelta(minutes=i)  # noqa: E731

    assert all(s["ok"] for s in hc.run_once(cfg, state, minute(0), alert)["targets"].values())
    srv.shutdown()
    srv.server_close()  # the service is stopped
    r1 = hc.run_once(cfg, state, minute(1), alert)
    assert r1["targets"]["vllm"]["consecutive_failures"] == 1 and sent == []  # one failure: no alert yet
    hc.run_once(cfg, state, minute(2), alert)
    assert len(sent) == 2 and all("DOWN" in m for m in sent)  # one alert per target, at the 2nd failure
    for i in range(3, 6):
        hc.run_once(cfg, state, minute(i), alert)
    assert len(sent) == 2  # still down: no repeated alerts

    srv2 = HTTPServer(("127.0.0.1", port), Handler)  # service comes back on the same port
    threading.Thread(target=srv2.serve_forever, daemon=True).start()
    try:
        r = hc.run_once(cfg, state, minute(6), alert)
    finally:
        srv2.shutdown()
        srv2.server_close()
    assert all(s["ok"] for s in r["targets"].values())
    assert len(sent) == 4 and all("recovered" in m for m in sent[2:])
    page = (state / "index.html").read_text()
    assert "AI Examiner health" in page and "UP" in page
    assert len((state / "alerts.log").read_text().splitlines()) == 4


def test_health_page_shows_down(tmp_path):
    cfg, state = write_cfg(tmp_path, free_port()), tmp_path / "state"
    hc.run_once(cfg, state, alert=lambda *a: "test")
    page = (state / "index.html").read_text()
    assert "DOWN" in page and json.loads((state / "status.json").read_text())["targets"]["vllm"]["ok"] is False


def test_example_config_has_no_secrets_and_valid_types():
    cfg = json.loads((Path(hc.__file__).parent / "health.example.json").read_text())
    assert {t["type"] for t in cfg["targets"]} <= set(hc.CHECKS)
    assert "webhook" not in json.dumps(cfg["targets"]).lower()
    assert {t["name"] for t in cfg["targets"]} == {"vllm-spark1", "postgres", "minio", "keycloak"}
