#!/usr/bin/env bash
# Tuesday 5 Jan, Student 3, ON Spark 1 — exit item 9 (serving part) in one command:
#   start vLLM -> wait until healthy -> local smoke test -> serving numbers -> fill contract #3
#   VLLM_API_KEY=<secret> ./scripts/week1/tuesday_spark1_serving.sh [model]
# Afterwards, from ANOTHER machine:  BASE=http://<spark-1>:8000 MODEL=<model> VLLM_API_KEY=... \
#   ./platform/serving/smoke_test.sh | tee platform/serving/smoke-output-$(date +%F).txt
set -euo pipefail
cd "$(dirname "$0")/../.."
export MODEL="${1:-${MODEL:-Qwen/Qwen3-32B}}"
: "${VLLM_API_KEY:?set VLLM_API_KEY}"
ADDR="$(ip -4 route get 1.1.1.1 | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1)}')"
DAY="$(date +%F)"

./platform/serving/start_vllm.sh
echo "Waiting for vLLM to load $MODEL (can take 10+ minutes the first time)..."
for i in $(seq 1 180); do
  curl -fsS http://127.0.0.1:8000/health >/dev/null 2>&1 && break
  sleep 10
  [ "$i" -eq 180 ] && { echo "vLLM not healthy after 30 min: docker logs vllm-interviewer"; exit 1; }
done
echo "vLLM is healthy."

BASE=http://127.0.0.1:8000 ./platform/serving/smoke_test.sh | tee "platform/serving/smoke-output-local-$DAY.txt"
nvidia-smi | tee "platform/serving/nvidia-smi-$DAY.txt"
python3 platform/serving/bench.py --base-url http://127.0.0.1:8000/v1 --model "$MODEL" --runs 5 \
  --out "eval/results/serving-spark1-$DAY.json"
python3 platform/serving/write_endpoints.py --base-url "http://$ADDR:8000/v1" --address "$ADDR"

echo
echo "Tell Students 1 and 4:  base_url=http://$ADDR:8000/v1  model=$MODEL  (API key out of band)"
echo "Then commit: platform/serving/*-$DAY.txt eval/results/serving-spark1-$DAY.json contracts/examples/model_endpoints.v0.example.json"
