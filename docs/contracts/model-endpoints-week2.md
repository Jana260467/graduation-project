# Model endpoints v0 review input

Ritaj Mohamed · Student 3 · Team 2

Use this sheet in the 11 January review with the tech lead and Student 1. The
doctor's guide calls this contract #1. The team plan says the repository uses #3. Record the number chosen by the tech lead in Student 4's change
log. This sheet uses the contract name so either numbering works.

| Field to review | Week 2 input | Evidence to record |
| --- | --- | --- |
| Host and base URL | Spark 1, private benchmark interface, TCP 8000 proposed | IT-approved address, allowed clients, exact URL and authentication method |
| Readiness | `GET /health` | HTTP 200; Student 4 uses this for minute polling |
| Model list | `GET /v1/models` | HTTP 200 with exactly the expected alias when authenticated |
| Benchmark | `POST /v1/chat/completions`, streamed, bearer key | Synthetic AI201 smoke response per slot, common benchmark settings, Student 1 acceptance |
| Model identity | One live model at a time | Slot, repository ID, exact model revision, served alias, installed vLLM version |
| Limits | 4096 context tokens proposed for comparable runs; common output cap agreed with Student 1 | Effective limit per candidate and agreed request limit |
| Time-outs | 10 s for the handoff probe. Benchmark connect/read time-outs require sign-off after warm-up. | Agreed values in the repository's existing `timeout_s` and limits fields |
| Spark 2 | No interviewer endpoint scheduled for Week 2 | Record address and scope only if IT and the tech lead confirm |

Record proposed changes with requester, reason and tech lead decision. Apply the
approved changes to the shared contract after the live values are available.


The repository already provides [the contract schema](../../contracts/model_endpoints.v0.schema.json)
and [the endpoint probe/writer](../../platform/serving/write_endpoints.py).
Write a private draft with the writer’s explicit output option and record the
agreed context, output cap, concurrency and time-out after the live probe.
