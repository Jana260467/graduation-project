# Plan for speakers 11–30 (Weeks 3–4)

**Status: PLAN (13 Dec 2026).** Update it on Thursday 14 January from the real Week 2 log: replace the targets below
with what is still missing after the first 10 speakers.

## Targets for the full set of 30

| Dimension | Target for 30 | Week 2 booking target (10) | Remaining target (20) |
|---|---|---|---|
| Gender | ≥ 12 F and ≥ 12 M | 5 F, 5 M | ≥ 7 F, ≥ 7 M (aim 10/10) |
| Dialect region | Cairo ≥ 8, Delta ≥ 8, Upper Egypt ≥ 8, other ≤ 6 | 3 / 3 / 3 / 1 | 5–7 each; other ≤ 5 |
| Age band | Mostly 18–24 (students), ≥ 6 aged 25+ | 7 at 18–24, 3 at 25+ | ≥ 3 more at 25+ |
| Room | about 2/3 quiet, 1/3 realistic | as booked | balance whatever Week 2 lacks |
| Microphone | headset; laptop mic for about 3 speakers | 1 laptop | 2 laptop |

## Schedule

| Week | Dates | Speakers | Sessions per day | Also |
|---|---|---|---|---|
| 3 | 17–21 Jan 2027 | spk-011 … spk-020 (10) | 3–4 per day, Sun–Wed, 2 reserves per day | Hand transcripts of Week 2 recordings start (Week 3 guide) |
| 4 | 24–28 Jan 2027 | spk-021 … spk-030 (10) | 3–4 per day, Sun–Wed, 2 reserves per day | Test set frozen in Week 4 (Week 1 guide slide 20); re-records done |

Dates follow the 20-week plan. Weeks 6–9 fall in Ramadan, so the recording must finish in Week 4.

## Steps

1. **Thu 14 Jan:** count the real Week 2 balance in `recording-log-week2.md` and adjust the remaining targets above.
2. **Thu 14 Jan:** ask the DPO whether the Week 2 approval covers Weeks 3–4 (expected yes, same protocol). Record the answer.
3. **By Sun 17 Jan:** book speakers 11–20 plus reserves. Recruit through the course channels named by the tech lead. Keep names on site only.
4. **Re-records:** every Week 2 turn with `rerecord_required = yes` gets a second session (`session_no = 2`) in Week 3, if the speaker agrees.
5. **Weekly:** run `check_recordings.py` on the whole set and keep the log current.
6. **End of Week 4:** freeze the test set: a final check report with 0 FAIL, the upload report, and a list of pseudonyms and turns. Store the list in `docs/speech/` with no personal data.

## Risks

| Risk | Sign | Action |
|---|---|---|
| Not enough Upper Egypt speakers | < 3 booked by Sun 17 Jan | Ask the tech lead to reach other faculties; accept "other" only after targets are met |
| No-shows | < 3 of 4 on a day | Reserves; book 2 per day |
| DPO approval limited to Week 2 | DPO says new approval needed | Request it on 14 Jan with the Week 2 report |
| Quality failures | > 10% FAIL in Week 2 | Review thresholds and the room with the tech lead before Week 3 |
