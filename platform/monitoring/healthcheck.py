"""Minute-by-minute health checks with one alert after two failures (Week 2, Student 4: exit item 8).

Run once per minute by the systemd timer in this folder (ai-examiner-health.timer):

    python platform/monitoring/healthcheck.py --config /etc/ai-examiner/health.json --state /var/lib/ai-examiner-health

Each run checks every target once, then:
* writes status.json and index.html (the health page) into the state folder;
* counts consecutive failures per target; on the 2nd consecutive failure it sends ONE alert to the
  integration (INT) channel; it does not alert again while the target stays down;
* when a target that was alerted answers again, it sends one "recovered" message.

Alert channel: a webhook URL read from the file named in "alert_webhook_file" (never from Git), or, if none,
the system log via `logger -t ai-examiner-health`. Target types: "http" (expects the status code, default 200)
and "tcp" (port accepts a connection). Only the Python standard library is used.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

FAILS_BEFORE_ALERT = 2


def check_http(t: dict, timeout: float) -> tuple[bool, str]:
    req = urllib.request.Request(t["url"], method="GET", headers=t.get("headers", {}))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - fixed internal URLs from config
            code = r.status
    except urllib.error.HTTPError as e:
        code = e.code
    except Exception as e:  # connection refused, time-out, DNS
        return False, f"{type(e).__name__}: {e}"[:200]
    ok = code == t.get("expect_status", 200)
    return ok, f"HTTP {code}"


def check_tcp(t: dict, timeout: float) -> tuple[bool, str]:
    try:
        with socket.create_connection((t["host"], int(t["port"])), timeout=timeout):
            return True, "port open"
    except OSError as e:
        return False, f"{type(e).__name__}: {e}"[:200]


CHECKS = {"http": check_http, "tcp": check_tcp}


def send_alert(text: str, cfg: dict, config_dir: Path) -> str:
    hook_file = cfg.get("alert_webhook_file")
    if hook_file:
        url = Path(hook_file if os.path.isabs(hook_file) else config_dir / hook_file).read_text().strip()
        body = json.dumps({"text": text}).encode()
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
        try:
            urllib.request.urlopen(req, timeout=10).close()  # noqa: S310
            return "webhook"
        except Exception as e:  # never let a broken channel stop the checks
            text = f"{text} (webhook failed: {type(e).__name__})"
    try:
        subprocess.run(["logger", "-t", "ai-examiner-health", text], check=False, timeout=5)
        return "syslog"
    except (OSError, subprocess.SubprocessError):
        print(text, file=sys.stderr)
        return "stderr"


def atomic_write(path: Path, text: str) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def render_page(status: dict) -> str:
    rows = "".join(
        f"<tr><td>{html.escape(n)}</td><td class='{'up' if s['ok'] else 'down'}'>{'UP' if s['ok'] else 'DOWN'}</td>"
        f"<td>{html.escape(s['detail'])}</td><td>{s['consecutive_failures']}</td>"
        f"<td>{html.escape(s.get('last_ok') or '-')}</td><td>{'yes' if s.get('alerted') else 'no'}</td></tr>"
        for n, s in status["targets"].items())
    return ("<!doctype html><meta charset='utf-8'><meta http-equiv='refresh' content='30'>"
            "<title>AI Examiner health</title><style>body{font-family:sans-serif;margin:2em}"
            "td,th{border:1px solid #999;padding:4px 8px}table{border-collapse:collapse}"
            ".up{color:#060;font-weight:bold}.down{color:#b00;font-weight:bold}</style>"
            f"<h1>AI Examiner health</h1><p>Checked {html.escape(status['checked_utc'])} UTC, every minute. "
            f"Alert after {FAILS_BEFORE_ALERT} failed checks in a row.</p>"
            "<table><tr><th>Service</th><th>State</th><th>Detail</th><th>Failures in a row</th>"
            f"<th>Last OK (UTC)</th><th>Alert sent</th></tr>{rows}</table>")


def run_once(config_path: Path, state_dir: Path, now=None, alert=send_alert) -> dict:
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    state_dir.mkdir(parents=True, exist_ok=True)
    state_file = state_dir / "status.json"
    prev = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {"targets": {}}
    stamp = (now or datetime.now(timezone.utc)).isoformat(timespec="seconds").replace("+00:00", "")
    timeout = float(cfg.get("timeout_s", 5))
    out = {"checked_utc": stamp, "targets": {}, "alerts": []}
    for t in cfg["targets"]:
        name = t["name"]
        p = prev["targets"].get(name, {})
        ok, detail = CHECKS[t["type"]](t, timeout)
        fails = 0 if ok else p.get("consecutive_failures", 0) + 1
        alerted = p.get("alerted", False)
        if not ok and fails == FAILS_BEFORE_ALERT and not alerted:
            msg = f"[AI Examiner] {name} DOWN: {FAILS_BEFORE_ALERT} failed checks in a row ({detail})"
            out["alerts"].append({"target": name, "kind": "down", "via": alert(msg, cfg, config_path.parent)})
            alerted = True
        if ok and alerted:
            msg = f"[AI Examiner] {name} recovered ({detail})"
            out["alerts"].append({"target": name, "kind": "recovered", "via": alert(msg, cfg, config_path.parent)})
            alerted = False
        out["targets"][name] = {"ok": ok, "detail": detail, "consecutive_failures": fails, "alerted": alerted,
                                "last_ok": stamp if ok else p.get("last_ok")}
    atomic_write(state_file, json.dumps(out, indent=2))
    atomic_write(state_dir / "index.html", render_page(out))
    with (state_dir / "alerts.log").open("a", encoding="utf-8") as f:
        for a in out["alerts"]:
            f.write(f"{stamp} {a['target']} {a['kind']} via {a['via']}\n")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path, required=True)
    ap.add_argument("--state", type=Path, required=True)
    ap.add_argument("--loop", action="store_true", help="check every 60 s without systemd (rehearsal only)")
    a = ap.parse_args(argv)
    while True:
        res = run_once(a.config, a.state)
        down = [n for n, s in res["targets"].items() if not s["ok"]]
        print(f"{res['checked_utc']} " + (f"DOWN: {', '.join(down)}" if down else "all up"))
        if not a.loop:
            return 1 if down else 0
        time.sleep(60)


if __name__ == "__main__":
    raise SystemExit(main())
