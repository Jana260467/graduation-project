# Speech evidence (Week 3, Student 2)

**Status on 24 Dec 2026: 0 of 30 full consented sessions, 0 of 10 checked transcripts. Exit check 6 is open.**
Totals only. Audio, transcripts, consent forms and participant details stay in approved storage, never here.

| Count | Achieved | Target |
|---|---|---|
| Full consented sessions | 0 | 30 |
| Partial sessions (not counted) | 2 | |
| Full sessions transcribed by hand | 0 | 10 |
| Full sessions checked by a second person | 0 | 10 |
| Turns PASS / WARN / FAIL / not checked | 4 / 2 / 0 / 0 | |
| Minutes recorded | 0.8 | |
| Word difference between two transcribers | not measured (0 turns) | |

The two partial sessions are the short tool trial of 24 December
([recording log](../speech/recording-log-week2.md)).

## Blockers

| Blocker | Owner | Needed by |
|---|---|---|
| DPO approval reference for the protocol and consent form: PENDING | DPO, followed up by Student 2 | Before the first full session, 12 Jan |
| First 10 speakers and 4 reserves are not booked | Student 2 | 12 and 13 Jan |
| USB headset: Bluetooth earbuds gave mostly silent takes in the trial | Student 2 | 12 Jan |
| A second person to check the transcripts is not named | Student 2 with Jana Alaa | 17 Jan |
| Target date differs: the Week 3 plan asks for 30 sessions by 21 Jan, the [Week 2 schedule](../speech/remaining-20-speakers-plan.md) reaches 30 on 28 Jan | Tech lead decides | 17 Jan |

## Steps for the first 10

1. Record with `models/speech/record_session.py`, then run `check_recordings.py`.
2. Type each transcript word for word in `transcripts.csv`, next to the recordings. Follow
   [protocol section 8](../recording-protocol.md) and the synthetic [example](transcripts.example.csv).
3. Use codes for people: `TR-1` types, `TR-2` listens and checks. They must be different people.
4. For about 10% of turns, `TR-2` types the turn again without seeing the first text. Put it in `second_text`.
5. Update the table above with this command. It prints totals only:

```bash
python models/speech/speech_evidence.py --metadata <on-site folder>/metadata.csv --transcripts <on-site folder>/transcripts.csv
```

## Evidence references

| Evidence | Reference | Status |
|---|---|---|
| DPO approval | | PENDING |
| Quality report for the first 10 | | PENDING |
| Transcript check for the first 10 | | PENDING |
