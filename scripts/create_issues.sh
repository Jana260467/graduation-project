#!/usr/bin/env bash
# Create the Week 1 labels and issues in the GitHub tracker (REST API only, safe to re-run:
# existing issues with the same title are skipped).
#   gh auth login     # first time only
#   ./scripts/create_issues.sh [owner/repo]
set -euo pipefail
REPO="${1:-$(gh repo view --json nameWithOwner -q .nameWithOwner)}"
echo "Creating labels and Week 1 issues in $REPO"

label() {  # name color description
  gh api -X POST "repos/$REPO/labels" -f name="$1" -f color="$2" -f description="$3" >/dev/null 2>&1 \
    || gh api -X PATCH "repos/$REPO/labels/$(printf %s "$1" | sed 's/ /%20/g')" -f color="$2" -f description="$3" >/dev/null
}
label "Team 1" "1f77b4" "Models: interviewer, questions, speech, grading, evaluation"
label "Team 2" "ff7f0e" "Integration: hardware, serving, platform, voice server"
label "Joint"  "2ca02c" "Both teams"
label "week-1" "9467bd" "Week 1 (3-6 Jan 2027)"
label "contract" "d62728" "Interface contract (tech lead approves)"

EXISTING="$(gh api "repos/$REPO/issues?state=all&per_page=100" --jq '.[].title')"
issue() {  # title, comma-separated labels, body
  if grep -Fxq "$1" <<<"$EXISTING"; then echo "  = $1 (exists)"; return; fi
  args=(-f title="$1" -f body="$3" -f "labels[]=week-1")
  IFS=',' read -ra L <<<"$2"; for l in "${L[@]}"; do args+=(-f "labels[]=$l"); done
  gh api -X POST "repos/$REPO/issues" "${args[@]}" >/dev/null
  echo "  + $1"
}
issue "Team 1 charter" "Team 1" "Student 1 (+2). One page in docs/team1-charter.md. Done: agreed Sunday."
issue "Candidate interviewer models table" "Team 1" "Student 1. docs/candidate-interviewer-models.md. Done: reviewed Sunday."
issue "Contract #1 Turn decision v0" "Team 1,contract" "Student 1. contracts/turn_decision.v0.schema.json + example. Done: approved Tuesday."
issue "Contract #4 Question item v0" "Team 1,contract" "Student 1. contracts/question_item.v0.schema.json + example. Done: approved Tuesday."
issue "Arabic quality check of 2-3 models (exit item 9)" "Joint" "Student 1 with expert, on Student 3's vLLM. eval/arabic_check/. Done: expert ratings recorded."
issue "Eval harness skeleton" "Team 1" "Student 1. eval/harness. Done: reads one export per file, has a test, runs on a Spark."
issue "Kick-off notes" "Team 1" "Student 2. docs/kickoff-notes.md. Done: shared Sunday evening."
issue "Recording protocol (exit item 12)" "Team 1" "Student 2. docs/recording-protocol.md. Done: reviewed Wednesday."
issue "Contract #2 Grade record v0" "Team 1,contract" "Student 2. contracts/grade_record.v0.schema.json + example."
issue "Contract #6 Eval harness input v0" "Team 1,contract" "Student 2. contracts/eval_harness_input.v0.schema.json + example."
issue "3 Arabic clips + references (on site only)" "Team 1" "Student 2. After DPO approval. Never in Git."
issue "Speech smoke test on Spark 2 (exit item 10)" "Team 1" "Student 2. scripts/week1/wednesday_spark2_speech.sh. Done: prints WER and duration per clip on Spark 2."
issue "Team 2 charter" "Team 2" "Student 3 (+4). docs/team2-charter.md."
issue "Spark setup checklist x2 (exit item 8)" "Team 2" "Student 3. platform/infra/spark_setup.sh on each Spark. Done: nvidia-smi shows the GPU on both."
issue "vLLM smoke test on Spark 1 (exit item 9)" "Team 2" "Student 3. scripts/week1/tuesday_spark1_serving.sh. Done: /health, /v1/models and chat answer from another machine."
issue "Serving numbers" "Team 2" "Student 3. platform/serving/bench.py -> eval/results/. TTFT, tok/s, memory."
issue "Contract #3 Model endpoints v0" "Team 2,contract" "Student 3. contracts/model_endpoints.v0.schema.json + example (filled by platform/serving/write_endpoints.py)."
issue "Repository + CODEOWNERS + branch protection (exit item 11)" "Team 2" "Student 4. scripts/github_setup.sh."
issue "CI green on a test commit (exit item 11)" "Team 2" "Student 4. .github/workflows/ci.yml."
issue "Contract #5 Session record v0" "Team 2,contract" "Student 4. contracts/session_record.v0.schema.json + example."
issue "Data inventory v0 to DPO (exit item 7)" "Joint" "Student 4. docs/data-inventory-v0.md + docs/requests/dpo-request.md."
issue "LiveKit dev + llm_smoke against Spark 1" "Team 2" "Student 4. scripts/week1/tuesday_spark1_voice.sh, saved output."
issue "IT agreement (exit item 12)" "Team 2" "Student 4. docs/it-agreement.md + docs/requests/it-request.md. Done: IT confirms in writing."
issue "Course shortlist (3 candidates) for kick-off" "Joint" "All. docs/course-shortlist.md."
issue "Paper notes (one per paper)" "Joint" "All. docs/paper-notes/. Shared by Wednesday."
echo "Done."
