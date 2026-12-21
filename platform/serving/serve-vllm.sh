#!/usr/bin/env bash
set -euo pipefail
: "${VLLM_BIN:?}" "${MODEL_ID:?}" "${MODEL_REVISION:?}" "${SERVED_MODEL:?}" "${BIND_IP:?}"
: "${PORT:?}" "${MAX_MODEL_LEN:?}" "${GPU_MEMORY_UTILIZATION:?}"
[[ "$MODEL_REVISION" =~ ^[[:xdigit:]]{40}$ ]] || { echo 'Set an exact model commit'; exit 2; }
[[ "$BIND_IP" != 0.0.0.0 && "$BIND_IP" != :: ]] || { echo 'Select a private interface'; exit 2; }
VLLM_API_KEY=$(cat "${CREDENTIALS_DIRECTORY:?}/api_key")
: "${VLLM_API_KEY:?Empty vLLM credential}"
export VLLM_API_KEY PYTHONUNBUFFERED=1
version=$("$VLLM_BIN" --version)
version=${version##*$'\n'}
# Optional per-model flags from vllm.env, e.g. "--reasoning-parser qwen3" (Qwen3) or "--trust-remote-code" (Jais)
read -r -a extra_args <<< "${VLLM_EXTRA_ARGS:-}"
label="model=$SERVED_MODEL source=$MODEL_ID revision=$MODEL_REVISION vllm=$version"

printf '%s starting\n' "$label"
"$VLLM_BIN" serve "$MODEL_ID" --revision "$MODEL_REVISION" \
  --served-model-name "$SERVED_MODEL" --host "$BIND_IP" --port "$PORT" \
  --max-model-len "$MAX_MODEL_LEN" --gpu-memory-utilization "$GPU_MEMORY_UTILIZATION" \
  --disable-log-requests --uvicorn-log-level info "${extra_args[@]}" 2>&1 |
  while IFS= read -r line; do printf '%s %s\n' "$label" "$line"; done
