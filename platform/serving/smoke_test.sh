#!/usr/bin/env bash
# vLLM smoke test (Student 3, exit item 9). Run from ANOTHER machine on the LAN.
# All three requests must answer. Save the output:
#   BASE=http://SPARK1_ADDRESS:8000 MODEL=Qwen/Qwen3-32B VLLM_API_KEY=... \
#     ./platform/serving/smoke_test.sh | tee platform/serving/smoke-output-$(date +%F).txt
set -euo pipefail

BASE="${BASE:-http://127.0.0.1:8000}"
MODEL="${MODEL:?set MODEL to the served model id}"
AUTH=()
[ -n "${VLLM_API_KEY:-}" ] && AUTH=(-H "Authorization: Bearer ${VLLM_API_KEY}")

echo "== $(date -Iseconds)  from $(hostname)  to $BASE"
echo
echo "== 1/3  GET /health"
curl -sS -o /dev/null -w "HTTP %{http_code}  time %{time_total}s\n" "$BASE/health"
echo
echo "== 2/3  GET /v1/models"
curl -sS "${AUTH[@]}" "$BASE/v1/models"; echo
echo
echo "== 3/3  POST /v1/chat/completions"
curl -sS "${AUTH[@]}" -H "Content-Type: application/json" \
  -w "\nHTTP %{http_code}  time %{time_total}s\n" \
  "$BASE/v1/chat/completions" \
  -d "{\"model\": \"${MODEL}\", \"max_tokens\": 80,
       \"messages\": [{\"role\": \"user\", \"content\": \"قل مرحبًا ثم اسأل سؤالًا واحدًا عن الخوارزميات.\"}]}"
echo
echo "== done"
