#!/usr/bin/env bash
# One command to check everything locally (same as CI).
set -euo pipefail
cd "$(dirname "$0")/.."
python contracts/validate.py
for f in platform/*/*.sh scripts/*.sh scripts/week1/*.sh; do bash -n "$f"; done
python course_materials/build_lo_mapping.py --check
python models/qgen/item_schema.py models/qgen/examples/*.json models/qgen/trial/*/AI201-*.json
pytest
(cd eval && python -m harness.run --input sample_exports --output results/local-run.json)
