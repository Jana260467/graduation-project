#!/usr/bin/env bash
# Student 4, Monday: everything GitHub needs, in one command (REST API, safe to re-run).
#   1. adds collaborators from scripts/github_usernames.txt (one username per line, '#' comments)
#   2. creates the tracker labels and Week 1 issues
#   3. protects main: PR required, CI check "test" must pass, code-owner review required
#   ./scripts/github_setup.sh [owner/repo]
set -euo pipefail
cd "$(dirname "$0")/.."
REPO="${1:-$(gh repo view --json nameWithOwner -q .nameWithOwner)}"
USERS_FILE="scripts/github_usernames.txt"

echo "== 1/3 collaborators"
if [ -f "$USERS_FILE" ]; then
  grep -v '^\s*#' "$USERS_FILE" | sed '/^\s*$/d' | while read -r u; do
    gh api -X PUT "repos/$REPO/collaborators/$u" -f permission=push >/dev/null && echo "  invited $u"
  done
else
  echo "  $USERS_FILE not found - skipped (copy scripts/github_usernames.example.txt)"
fi

echo "== 2/3 tracker"
./scripts/create_issues.sh "$REPO"

echo "== 3/3 branch protection on main"
gh api -X PUT "repos/$REPO/branches/main/protection" --input - >/dev/null <<'JSON'
{
  "required_status_checks": {"strict": false, "contexts": ["test"]},
  "enforce_admins": false,
  "required_pull_request_reviews": {"required_approving_review_count": 1, "require_code_owner_reviews": true, "dismiss_stale_reviews": false},
  "restrictions": null,
  "allow_force_pushes": false,
  "allow_deletions": false
}
JSON
gh api "repos/$REPO/branches/main/protection" --jq '"  PR reviews: \(.required_pull_request_reviews.required_approving_review_count), code owners: \(.required_pull_request_reviews.require_code_owner_reviews), checks: \(.required_status_checks.contexts)"'
echo "Done. Remember: fill real usernames in .github/CODEOWNERS."
