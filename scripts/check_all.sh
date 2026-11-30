#!/usr/bin/env bash
# One command to check everything locally (same as CI).
set -euo pipefail
cd "$(dirname "$0")/.."
python contracts/validate.py
for f in platform/*/*.sh scripts/*.sh scripts/week1/*.sh; do bash -n "$f"; done
pytest
(cd eval && python -m harness.run --input sample_exports --output results/local-run.json)
