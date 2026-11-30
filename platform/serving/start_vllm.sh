#!/usr/bin/env bash
# Start vLLM on Spark 1 (Student 3). Follows NVIDIA's DGX Spark vLLM playbook
# (build.nvidia.com/spark/vllm): run vLLM from NVIDIA's container with the GPU.
# Check the playbook for the current container tag and set VLLM_IMAGE to it.
#
#   MODEL=Qwen/Qwen3-32B VLLM_API_KEY=change-me ./platform/serving/start_vllm.sh
set -euo pipefail

MODEL="${MODEL:-Qwen/Qwen3-32B}"
VLLM_IMAGE="${VLLM_IMAGE:-nvcr.io/nvidia/vllm:25.11-py3}"   # <- use the tag from the playbook
PORT="${PORT:-8000}"
MAX_LEN="${MAX_LEN:-32768}"
GPU_UTIL="${GPU_UTIL:-0.80}"          # leave room for ASR/TTS later
MODELS_DIR="${MODELS_DIR:-/data/models}"  # on the fast disk (see Spark setup checklist)
NAME="${NAME:-vllm-interviewer}"
: "${VLLM_API_KEY:?set VLLM_API_KEY (shared with callers out of band, never in Git)}"

docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d --name "$NAME" --gpus all --ipc=host --restart unless-stopped \
  -p "${PORT}:8000" \
  -v "${MODELS_DIR}:/root/.cache/huggingface" \
  -e HF_TOKEN="${HF_TOKEN:-}" \
  "$VLLM_IMAGE" \
  vllm serve "$MODEL" \
    --host 0.0.0.0 --port 8000 \
    --max-model-len "$MAX_LEN" \
    --gpu-memory-utilization "$GPU_UTIL" \
    --api-key "$VLLM_API_KEY"

echo "Started $NAME with $MODEL. Follow the load with: docker logs -f $NAME"
echo "When 'Application startup complete' appears, run ./platform/serving/smoke_test.sh from ANOTHER machine."
