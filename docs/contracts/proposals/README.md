# Contract v0.2 proposals (Student 1) — ready for the tech lead

These files are **not in force**. They turn the proposals in
[student1-review-notes-week2.md](../student1-review-notes-week2.md) into schema files with a valid example each,
so that Monday's review can approve them field by field. Only after the TL approves and Student 4 logs the
change in `docs/contracts/CHANGELOG.md` are they copied into `contracts/` (by pull request, from their drafter).

| Proposal | Replaces | Main changes |
|---|---|---|
| [turn_decision.v0.2.proposal.schema.json](turn_decision.v0.2.proposal.schema.json) + [example](turn_decision.v0.2.proposal.example.json) | `contracts/turn_decision.v0.schema.json` | actions ask / follow_up / close (+ `follow_up_kind`), `validator` block, `model.policy_version` |
| [question_item.v0.2.proposal.schema.json](question_item.v0.2.proposal.schema.json) + [example](question_item.v0.2.proposal.example.json) | `contracts/question_item.v0.schema.json` | = item schema v0: blueprint cell + topic, follow-ups, rubric criteria, verbatim source with page, SME review required for approval, author model/SME |

Mapping of the v0 turn actions: greet → ask · ask_question → ask · move_on → ask · follow_up → follow_up (probe) ·
clarify → follow_up (clarify) · repeat → follow_up (repeat) · encourage → follow_up (encourage) · end_session → close.

When approved, the benchmark follows automatically: its system prompt reads the action list from
`contracts/turn_decision.*.schema.json`. All three models must then be run against the same version.

`tests/test_contract_proposals.py` checks both examples validate and every v0 action has a v0.2 mapping.
