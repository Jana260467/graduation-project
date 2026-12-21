# Contracts change log

Every change requested at the contracts review (guide slide 8). Guide numbering; repository file names in `review-week2.md`.
A schema file changes only after the TL approves, by a pull request that names the CL number. Version 1 is frozen in Week 3.
Pre-filled 21 Dec 2026 from the students' review notes: **every decision is PENDING until Monday 11 January 2027.**

| CL | Contract | Field | Requested by | Why | TL decision | Date | PR |
|---|---|---|---|---|---|---|---|
| CL-01 | 1 Model endpoints | limits / context | Student 3 | Same 4096-token context for comparable benchmark runs | PENDING | | |
| CL-02 | 1 Model endpoints | timeout_s | Student 3 | 10 s probe; benchmark time-outs set after warm-up | PENDING | | |
| CL-03 | 1 Model endpoints | Spark 2 entry | Student 3 | No interviewer endpoint on Spark 2 in Week 2 | PENDING | | |
| CL-04 | 2 Turn decision | action | Student 1 | Guide asks for ask / follow_up / close; map the 8 v0 actions, keep detail in follow_up_kind | PENDING | | |
| CL-05 | 2 Turn decision | validator (new) | Student 1 | Guide asks for a validator; record which check ran before the turn was spoken | PENDING | | |
| CL-06 | 2 Turn decision | model.prompt_version → policy_version | Student 1 | Interviewer policy = prompt + rules; benchmark already records it | PENDING | | |
| CL-07 | 2 Turn decision | version | Student 1 | 0.1.0 → 0.2.0 once approved | PENDING | | |
| CL-08 | 3 Grade record | criteria[].criterion_id | Student 2 | Accepts any string; pattern C1–C4 | PENDING | | |
| CL-09 | 3 Grade record | criteria[].evidence_quotes | Student 2 | Rubric rule 2: every score quotes the student (minItems 1, or flag no_answer) | PENDING | | |
| CL-10 | 3 Grade record | criteria[].confidence (new) | Student 2 | Week 1 guide example has per-criterion confidence | PENDING | | |
| CL-11 | 3 Grade record | total / weighted_score | Student 2 | Rubric weights 40/30/20/10 vs unweighted total: one mark for both teams | PENDING | | |
| CL-12 | 3 Grade record | flags: low_agreement vs council_disagreement | Student 2 | Guide example name differs from ours | PENDING | | |
| CL-13 | 3 Grade record | human_review.decision (new) | Student 2 | Requirements R7: examiners decide; record accepted / changed / rejected | PENDING | | |
| CL-14 | 4 Question item | blueprint_cell, follow_ups, rubric_criteria, source.page, author.kind | Student 1 | Guide's item fields (slide 11) | PENDING | | |
| CL-15 | 4 Question item | status approved needs an SME review | Student 1 | Only experts approve (slide 11) | PENDING | | |
| CL-16 | 4 Question item | ID format and level scale | Student 1 | Ours AI201-LO03-B4-0009 with Bloom 1–6; guide example BLM-3-017 with level 1–4. TL decides | PENDING | | |
| CL-17 | 5 Session record | retention_until | Student 4 / DPO | Needs the DPO's retention period | PENDING | | |
| CL-18 | 5 Session record | consent → AI-disclosure version | Student 4 / DPO | Show which disclosure text the student saw | PENDING | | |
| CL-19 | 6 Evaluation export | grades[].session_id = session.session_id | Student 2 | A grade from another session is accepted today | PENDING | | |
| CL-20 | 6 Evaluation export | references.transcripts[].turn_index | Student 2 | Must be a student turn in this session | PENDING | | |
| CL-21 | 6 Evaluation export | second_text / second_transcriber (new) | Student 2 | Protocol: 10% double transcription | PENDING | | |
| CL-22 | 6 Evaluation export | speech test set outside contract 6 | Student 2 | Test-set clips are not exam sessions; keep metadata.csv | PENDING | | |
