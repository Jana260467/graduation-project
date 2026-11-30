# Week 1 deliverables – index and status

**Legend:** ✅ ready in the repo (code runs, tests pass) · 📝 ready, needs a meeting / sign-off / a real value filled in ·
🏢 needs on-site work in Week 1 (hardware, people, audio) — the script or form is ready.

Items marked 🏢 cannot be done before the Sparks, the experts and the DPO are available (3–6 Jan 2027).
Each has a ready script and a "done when" check so it can be finished in minutes on the day.

## Shared
| Deliverable | Where | Status |
|---|---|---|
| Pilot course (AI201) with outcomes, lectures, question bank, rubric | [course/AI201/](../course/AI201/README.md) | ✅ |
| Course shortlist of three + scoring sheet | [course-shortlist.md](course-shortlist.md) | 📝 decide at kick-off |
| One note per paper | [paper-notes/](paper-notes/README.md) (6 notes) | ✅ |
| Six contracts v0 (exit item 6) | [contracts/](../contracts/) + `python contracts/validate.py` | 📝 tech-lead approval Tue |

## Student 1 – Team 1 lead
| Deliverable | Where | Status |
|---|---|---|
| Team 1 charter | [team1-charter.md](team1-charter.md) | 📝 agree Sun |
| Candidate interviewer models table | [candidate-interviewer-models.md](candidate-interviewer-models.md) | 📝 review Sun |
| Contract #1 Turn decision v0 | `contracts/turn_decision.v0.schema.json` + example | 📝 approve Tue |
| Contract #4 Question item v0 (+ item ID format) | `contracts/question_item.v0.schema.json` + example | 📝 approve Tue |
| Arabic quality check | [eval/arabic_check/](../eval/arabic_check/README.md): prompts, runner, scoring → harness results, note template | 🏢 Tue with expert on Spark 1 |
| Eval harness skeleton | [eval/harness/](../eval/README.md), tests in `eval/tests` | ✅ (run once on a Spark) |
| 2 paper notes | voice-AI, Bloom QG | ✅ |

## Student 2 – Speech and grading
| Deliverable | Where | Status |
|---|---|---|
| Kick-off notes | [kickoff-notes.md](kickoff-notes.md) (agenda, expected decisions pre-filled) | 📝 fill in Sun |
| Recording protocol | [recording-protocol.md](recording-protocol.md) | 📝 review Wed |
| Contract #2 Grade record v0 | `contracts/grade_record.v0.schema.json` + example | 📝 approve Tue |
| Contract #6 Eval harness input v0 | `contracts/eval_harness_input.v0.schema.json` + example | 📝 approve Tue |
| 3 test clips + references | on site only, never in Git | 🏢 after DPO approval |
| Speech smoke test | `scripts/week1/wednesday_spark2_speech.sh` | 🏢 Wed on Spark 2, one command |
| 5 paper notes | voice-AI, LLM-as-a-Judge, LLM-Rubric, Arabic ASR Leaderboard, QwenCleo-ASR | ✅ |

## Student 3 – Team 2 lead
| Deliverable | Where | Status |
|---|---|---|
| Team 2 charter | [team2-charter.md](team2-charter.md) | 📝 agree Sun |
| Spark setup checklist × 2 | `sudo platform/infra/spark_setup.sh spark-1` (and spark-2) → `docs/spark-reports/*.md`; manual list in [spark-setup-checklist.md](spark-setup-checklist.md) | 🏢 Mon, one command per Spark |
| vLLM smoke test | `scripts/week1/tuesday_spark1_serving.sh` (start → wait → smoke → bench → contract #3), then `smoke_test.sh` from a laptop | 🏢 Tue noon, one command |
| Serving numbers | `platform/serving/bench.py` → `eval/results/serving-spark1.json` | 🏢 Tue |
| Contract #3 Model endpoints v0 | `contracts/model_endpoints.v0.schema.json` + example, filled automatically by `write_endpoints.py` | 📝 approve Tue |
| 1 paper note | voice-AI | ✅ |

## Student 4 – Platform, voice server, repository
| Deliverable | Where | Status |
|---|---|---|
| Repository + CODEOWNERS | this repo, [.github/CODEOWNERS](../.github/CODEOWNERS); `scripts/github_setup.sh` adds collaborators + branch protection | 📝 usernames needed; run the script once |
| Tracker | 25 issues with Team 1 / Team 2 / Joint labels | ✅ **created on GitHub** |
| CI | [.github/workflows/ci.yml](../.github/workflows/ci.yml) | ✅ runs on every PR |
| Contract #5 Session record v0 | `contracts/session_record.v0.schema.json` + example | 📝 approve Tue |
| Data inventory v0 | [data-inventory-v0.md](data-inventory-v0.md) (7 data types) + [email ready](requests/dpo-request.md) | 📝 send to DPO |
| LiveKit + agent test | `scripts/week1/tuesday_spark1_voice.sh` (LiveKit dev → `livekit_check.py` → `llm_smoke.py`, outputs saved) | 🏢 Tue on Spark 1, one command |
| IT agreement | [it-agreement.md](it-agreement.md) + [email ready](requests/it-request.md) | 🏢 Wed, IT confirms in writing |
| Step-by-step checklist | [STUDENT4_STEPS.md](STUDENT4_STEPS.md) | ✅ |
| 1 paper note | voice-AI | ✅ |

## The 12 exit items (Wednesday 14:00)
| # | Exit item | Repo support | Still needed |
|---|---|---|---|
| 1 | Project charter approved by sponsor | [project-charter.md](project-charter.md) + [email](requests/sponsor-request.md) | Sponsor approval |
| 2 | Two team leads named, charters agreed | Both charters | Agreement Sun |
| 3 | Pilot course chosen, scoring sheet kept | Shortlist + AI201 package | Decision at kick-off |
| 4 | Rubric owners and two examiners named | AI201 rubric v0, [examiners-and-rubric-owners.md](examiners-and-rubric-owners.md) | Names, hours |
| 5 | RACI agreed | [raci.md](raci.md) | Tech lead agrees |
| 6 | Six contracts drafted (v0) | All six + validator + tests | Approval Tue |
| 7 | Data inventory v0 shared with DPO | data-inventory-v0.md | Send to DPO |
| 8 | Both Sparks set up and reachable | Setup checklist | On site |
| 9 | vLLM on Spark 1, Arabic checked | Serving scripts + Arabic check kit | On site + expert |
| 10 | Three Arabic clips with first WER | Speech smoke test | Clips + Spark 2 |
| 11 | Repository with owners, tracker, CI | Repo, CI green, 25 issues created | Usernames → `scripts/github_setup.sh` |
| 12 | IT hours agreed, recording protocol reviewed | it-agreement.md, recording-protocol.md | IT + review |

## Also prepared
- Charter gives/needs comparison (Student 4's Sunday task): [charter-gives-needs-check.md](charter-gives-needs-check.md) — 4 mismatches found.
- Contracts presentation for Tuesday: [contracts-overview.md](contracts-overview.md).
- Consent form (English + Arabic) for the DPO: [consent-form.md](consent-form.md).
- Ready-to-send emails: [requests/](requests/README.md) (DPO, IT, Arabic expert, sponsor).

## What could not be done in advance, and why
| Item | Why it can't be done from here | What makes it quick on the day |
|---|---|---|
| Spark setup, vLLM on Spark 1, serving numbers | The Sparks are physical machines that arrive in January | One script per day in `scripts/week1/` and `platform/infra/spark_setup.sh` |
| Speech WER on real clips | Needs 3 consenting people recorded after DPO approval; audio must stay on site | `scripts/week1/wednesday_spark2_speech.sh` |
| Arabic quality ratings | Ratings must come from a real Arabic expert, not invented | `eval/arabic_check/` produces the sheet and scores it |
| Sign-offs (sponsor, tech lead, DPO, IT, experts) | Only those people can approve | Drafts and emails ready in `docs/` and `docs/requests/` |
| Kick-off notes, team decisions | The meeting is on Sunday 3 Jan | Agenda and expected decisions pre-filled |
| CODEOWNERS usernames, collaborators, branch protection | Needs the other students' GitHub usernames; branch settings must be changed by the repo owner | `scripts/github_setup.sh` does all of it in one run |
| Chat channels (Team 1, Team 2, Joint) | Created in your chat app by a person | – |
