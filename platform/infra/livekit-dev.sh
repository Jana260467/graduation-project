#!/usr/bin/env bash
# Start a LiveKit server in dev mode on Spark 1 (Student 4, Tuesday afternoon).
# Dev mode uses the built-in key pair  devkey / secret  — for the LAN test only, never in production.
#   ./platform/infra/livekit-dev.sh          # start
#   ./platform/infra/livekit-dev.sh stop     # stop
set -euo pipefail
NAME="${NAME:-livekit-dev}"
IMAGE="${LIVEKIT_IMAGE:-livekit/livekit-server:latest}"   # pin a version tag after the first successful run

if [ "${1:-start}" = "stop" ]; then
  docker rm -f "$NAME" 2>/dev/null || pkill -f "livekit-server --dev" || true
  echo "stopped $NAME"; exit 0
fi

if ! docker info >/dev/null 2>&1; then
  # No Docker daemon: use the livekit-server binary (install: curl -sSL https://get.livekit.io | bash)
  command -v livekit-server >/dev/null || { echo "need Docker or the livekit-server binary" >&2; exit 1; }
  nohup livekit-server --dev --bind 0.0.0.0 > "/tmp/$NAME.log" 2>&1 &
  echo "started livekit-server binary (log /tmp/$NAME.log)"
else
docker rm -f "$NAME" >/dev/null 2>&1 || true
# 7880 HTTP/WebSocket API, 7881 RTC over TCP, 7882/udp RTC over UDP
docker run -d --name "$NAME" --restart unless-stopped \
  -p 7880:7880 -p 7881:7881 -p 7882:7882/udp \
  "$IMAGE" --dev --bind 0.0.0.0
fi

for i in $(seq 1 20); do
  if curl -fsS "http://127.0.0.1:7880" >/dev/null 2>&1; then
    echo "LiveKit dev server is up: ws://$(hostname -I 2>/dev/null | awk '{print $1}'):7880  (key devkey / secret secret)"
    echo "Next: python platform/agent/llm_smoke.py --base-url http://127.0.0.1:8000/v1 --model <model id> | tee platform/agent/llm_smoke-output-\$(date +%F).txt"
    exit 0
  fi
  sleep 1
done
echo "LiveKit did not answer on :7880 — check: docker logs $NAME" >&2
exit 1
