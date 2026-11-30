# Team 2 charter – Integration (hardware, serving, platform, voice server)

**Version:** draft for Sunday 3 Jan 2027 · **Lead:** Student 3 · **Members:** Student 3, Student 4 · **Agreed on:** ____

## Mission
Give the project a reliable place to run: both DGX Sparks set up and reachable, every model call served through
one documented service (vLLM on Spark 1), a voice server that connects students to the examiner, and a shared
repository with owners, a tracker and CI.

## What Team 2 owns
| Area | Owner | Repository folder |
|---|---|---|
| DGX Spark 1 and 2 setup and access | Student 3 | `docs/spark-setup-checklist.md` |
| Model serving (vLLM), serving numbers | Student 3 | `platform/serving/` |
| Model endpoints registry (contract #3) | Student 3 | `contracts/` |
| Repository, CODEOWNERS, tracker, CI | Student 4 | `.github/`, `scripts/` |
| Voice server (LiveKit) and agent | Student 4 | `platform/infra/`, `platform/agent/` |
| Session record (contract #5) | Student 4 | `contracts/` |
| Data inventory (with the DPO), IT agreement | Student 4 | `docs/` |

## What Team 2 gives
| To | What | When |
|---|---|---|
| Everyone | Repository link | Mon 4 Jan morning |
| Students 1, 2 | Contract #5 Session record | Mon 4 Jan |
| Student 4 | Spark 1 address and account | Tue 5 Jan morning |
| Students 1, 4 | vLLM running on Spark 1, model ID, contract #3 | Tue 5 Jan noon |
| Student 2 | Spark 2 access | Wed 6 Jan morning |
| DPO | Data inventory v0 | Tue 5 Jan |

## What Team 2 needs
| From | What | When |
|---|---|---|
| All students + tech lead | GitHub usernames | before Mon 4 Jan |
| Students 1, 3 | Both team charters (to compare gives/needs) | Sun 3 Jan evening |
| Student 1 | Contract #1, item ID format, models to check | Mon 4 Jan |
| Student 2 | Contract #6, speech model name and version | Tue 5 Jan |
| IT | Network access, fixed addresses, accounts, backup target, hours | Mon–Wed |
| DPO | Answers on the data inventory | Tue 5 Jan |

## Working agreements
- Stand-up 9:45 daily (15 min). Changes to a Spark are written in its checklist the same day.
- No secrets in Git (API key, HF token go in `.env`, which is ignored). Contracts change only through the tech lead.

## Week 1 success measures
`nvidia-smi` works on both Sparks · vLLM answers `/health`, `/v1/models` and a chat request from another machine ·
TTFT, tokens/s and memory recorded · repository with owners, tracker and green CI · LiveKit + `llm_smoke.py`
output saved · IT hours agreed in writing.
