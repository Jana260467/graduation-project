#!/usr/bin/env bash
# Wednesday 6 Jan, Student 2, ON Spark 2 — exit item 10 in one command.
#   ./scripts/week1/wednesday_spark2_speech.sh [/data/speech/week1]
# The folder holds the 3 consented clips + metadata.csv (file,speaker_ref,reference). Never in Git.
set -euo pipefail
cd "$(dirname "$0")/../.."
CLIPS="${1:-/data/speech/week1}"
DAY="$(date +%F)"
[ -f "$CLIPS/metadata.csv" ] || { echo "missing $CLIPS/metadata.csv"; exit 1; }
python3 -m venv .venv-speech && . .venv-speech/bin/activate
pip install -q -r requirements.txt -r requirements-speech.txt
python models/speech/smoke_test.py --clips "$CLIPS" --out "eval/results/speech-smoke-spark2-$DAY.json" \
  | tee "models/speech/smoke-output-spark2-$DAY.txt"
echo "Commit models/speech/smoke-output-spark2-$DAY.txt and eval/results/speech-smoke-spark2-$DAY.json (scores only, no audio)."
