#!/usr/bin/env bash
# Create the Week 1 labels and issues in the GitHub tracker. Run ONCE (Student 4, Monday).
#   gh auth login     # first time only
#   ./scripts/create_issues.sh [owner/repo]
set -euo pipefail
REPO="${1:-$(gh repo view --json nameWithOwner -q .nameWithOwner)}"
echo "Creating labels and Week 1 issues in $REPO"

label() { gh label create "$1" --repo "$REPO" --color "$2" --description "$3" --force >/dev/null; }
label "Team 1" "1f77b4" "Models: interviewer, questions, speech, grading, evaluation"
label "Team 2" "ff7f0e" "Integration: hardware, serving, platform, voice server"
label "Joint"  "2ca02c" "Both teams"
label "week-1" "9467bd" "Week 1 (3-6 Jan 2027)"
label "contract" "d62728" "Interface contract (tech lead approves)"

issue() {  # title, labels, body
  gh issue create --repo "$REPO" --title "$1" --label "$2" --label "week-1" --body "$3" >/dev/null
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
issue "Speech smoke test on Spark 2 (exit item 10)" "Team 1" "Student 2. models/speech/smoke_test.py. Done: prints WER and duration per clip on Spark 2."
issue "Team 2 charter" "Team 2" "Student 3 (+4). docs/team2-charter.md."
issue "Spark setup checklist x2 (exit item 8)" "Team 2" "Student 3. docs/spark-setup-checklist.md. Done: nvidia-smi shows the GPU on both."
issue "vLLM smoke test on Spark 1 (exit item 9)" "Team 2" "Student 3. platform/serving/. Done: /health, /v1/models and chat answer from another machine."
issue "Serving numbers" "Team 2" "Student 3. platform/serving/bench.py -> eval/results/. TTFT, tok/s, memory."
issue "Contract #3 Model endpoints v0" "Team 2,contract" "Student 3. contracts/model_endpoints.v0.schema.json + example."
issue "Repository + CODEOWNERS + branch protection (exit item 11)" "Team 2" "Student 4."
issue "CI green on a test commit (exit item 11)" "Team 2" "Student 4. .github/workflows/ci.yml."
issue "Contract #5 Session record v0" "Team 2,contract" "Student 4. contracts/session_record.v0.schema.json + example."
issue "Data inventory v0 to DPO (exit item 7)" "Joint" "Student 4. docs/data-inventory-v0.md."
issue "LiveKit dev + llm_smoke against Spark 1" "Team 2" "Student 4. platform/infra/livekit-dev.sh, platform/agent/llm_smoke.py, saved output."
issue "IT agreement (exit item 12)" "Team 2" "Student 4. docs/it-agreement.md. Done: IT confirms in writing."
issue "Course shortlist (3 candidates) for kick-off" "Joint" "All. docs/course-shortlist.md."
issue "Paper notes (one per paper)" "Joint" "All. docs/paper-notes/. Shared by Wednesday."
echo "Done."
