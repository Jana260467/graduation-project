#!/usr/bin/env bash
# Tuesday 5 Jan afternoon, Student 4, ON Spark 1 (after vLLM is running):
#   LiveKit dev server -> LiveKit check -> llm_smoke against vLLM, outputs saved for the PR
#   VLLM_API_KEY=<secret> ./scripts/week1/tuesday_spark1_voice.sh [model]
set -euo pipefail
cd "$(dirname "$0")/../.."
MODEL="${1:-${MODEL:-Qwen/Qwen3-32B}}"
DAY="$(date +%F)"
pip install -q -r requirements.txt livekit-api
./platform/infra/livekit-dev.sh
python3 platform/agent/livekit_check.py | tee "platform/agent/livekit-check-output-$DAY.txt"
python3 platform/agent/llm_smoke.py --base-url http://127.0.0.1:8000/v1 --model "$MODEL" \
  --results "eval/results/agent-smoke-$DAY.json" | tee "platform/agent/llm_smoke-output-$DAY.txt"
echo "Commit platform/agent/*-$DAY.txt and eval/results/agent-smoke-$DAY.json by PR."
