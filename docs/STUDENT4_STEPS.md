# Student 4 step-by-step checklist (Week 1)

## Before Sunday 3 Jan
- [ ] Install Git, GitHub CLI (`gh`), Docker Desktop, Python 3.11+, VS Code (see [.vscode/README.md](../.vscode/README.md)).
- [ ] Collect GitHub usernames of all four students and the tech lead.
- [ ] Apply for the GitHub Student Developer Pack (branch protection on a private repo needs GitHub Pro).
- [ ] Clone this repo, `pip install -r requirements.txt`, run `pytest` → all green.
- [ ] Practise: `python platform/serving/mock_vllm.py` in one terminal, `python platform/agent/llm_smoke.py --model mock/arabic-examiner` in another.
- [ ] Read the voice-AI oral assessment paper note and LiveKit's Agents quickstart.

## Sunday 3 Jan
- [ ] Kick-off (represent the frontend role).
- [ ] Evening: compare both charters' *gives* and *needs* tables; send mismatches to the tech lead.

## Monday 4 Jan
- [ ] Replace the placeholders in [.github/CODEOWNERS](../.github/CODEOWNERS) with real usernames.
- [ ] Add collaborators: `gh api -X PUT repos/OWNER/REPO/collaborators/USERNAME -f permission=push`
- [ ] Branch protection on `main`: require a PR, 1 approval, **code-owner review**, CI status check `test`.
- [x] Tracker issues and labels already created (re-running `./scripts/create_issues.sh` skips existing ones).
- [ ] Put usernames in `scripts/github_usernames.txt`, run `./scripts/github_setup.sh` (collaborators + branch protection).
- [ ] Push a test commit on a branch, open a PR → CI green tick.
- [ ] Create the Team 1, Team 2 and Joint chat channels; send the repo link to everyone.
- [ ] Review contract #5 (session record).

## Tuesday 5 Jan
- [ ] Present contract #5 at the contracts session.
- [ ] Data inventory with the DPO ([data-inventory-v0.md](data-inventory-v0.md)).
- [ ] Afternoon on Spark 1: `./platform/infra/livekit-dev.sh`, then
      `python platform/agent/llm_smoke.py --base-url http://127.0.0.1:8000/v1 --model <model id> | tee platform/agent/llm_smoke-output-2027-01-05.txt`
- [ ] Commit the saved output by PR.

## Wednesday 6 Jan
- [ ] Meet IT ([it-agreement.md](it-agreement.md)); get written confirmation.
- [ ] Paper note. Report on exit items 7, 11 and 12 at 14:00.
