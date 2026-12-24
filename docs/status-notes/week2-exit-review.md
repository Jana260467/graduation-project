# Week 2 exit record — Thursday 14 January 2027, 14:00 (guide slide 16)

Week 2 is done when all twelve are ticked. Owner of this file: Student 4. Prepared 21 December 2026: the
**Prepared** column is what exists in the repository now (all tested off site); the **Shown on site** column is
filled on Thursday from live evidence only. Anything not ticked becomes the first Week 3 task with an owning team.

| # | Exit item | Owner (team) | Prepared (21 Dec) | Evidence to show Thursday | Shown on site | Tick |
|---|---|---|---|---|---|---|
| 1 | All Week 1 carry-overs closed | TL, Student 4 (joint) | Register pre-filled: `docs/planning/week1-carry-overs.md` | Every row closed or escalated in writing by Tue 12 Jan | | [ ] |
| 2 | Requirements v1 signed | TL; editor Student 2 | `docs/requirements-v1.md` draft: 14 decisions proposed, 6 open questions (PR #29) | Signed by sponsor and both leads | | [ ] |
| 3 | Contracts v0 reviewed; change log | TL, both leads; log Student 4 | `docs/contracts/review-week2.md`, `CHANGELOG.md` (22 proposals, all pending) | TL decision on every row | | [ ] |
| 4 | Benchmark report for 3 models | Student 1 (Team 1) | Runner, 30 prompts, blind sheet, report generator; 94 tests (PR #30, merged) | `docs/benchmark-week2.md` with 5 measures × 3 models from Spark 1 | | [ ] |
| 5 | 10 speakers recorded with consent | Student 2 (Team 1) | Recording, check, upload tools; protocol v0.2; script 23 turns ≈ 9.6 min; **microphone fix** (PR #29 + mic patch) | 10 sessions, log, files in `speech-raw` | | [ ] |
| 6 | Item schema v0; generation prompt v0 | Student 1 (Team 1) | `models/qgen/item_schema.v0.json`, `generation-prompt-v0.md`, trial 6 items (none approved) | Re-run on Spark 1 with the chosen model | | [ ] |
| 7 | Postgres, MinIO, Keycloak running | Student 3; realm Student 4 (Team 2) | Compose stack rehearsed locally (PR #31); realm `platform/infra/keycloak/realm-ai-examiner.json` | Three healthy services before and after a reboot; test users log in with their role | | [ ] |
| 8 | vLLM service with health checks | Student 3; checks Student 4 (Team 2) | `vllm.service`, launcher, probe (PR #31); `platform/monitoring/` timer, one alert after 2 failures, health page | Kill the process: back within a minute; one alert after 2 failed checks | | [ ] |
| 9 | Backup target; one restore tested | Student 3 with IT (Team 2) | `backup.sh`, `restore-test.sh`; local synthetic restore passed | IT names the target; one witnessed restore | | [ ] |
| 10 | Remote-access policy v0 | IT; filed by Student 4 | — (IT writes it) | Policy filed: who may log in from outside, and how | | [ ] |
| 11 | Consent and disclosure draft | DPO; filed by Student 4 | Recording consent from Week 1 (`docs/consent-form.md`); exam consent + AI disclosure not yet written (DPO writes it) | DPO draft covering the five points on slide 14 | | [ ] |
| 12 | Course material in the repo | SME; filed by Student 4 | Register `docs/course/SOURCES.md`; team-written AI201 package exists | Experts' originals in `docs/course/` with sources | | [ ] |
