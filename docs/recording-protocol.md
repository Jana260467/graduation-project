# Speech test-set recording protocol v0.2 (Student 2)

**Purpose:** record a speech test set to measure speech-recognition accuracy (WER) on the way our students speak
in an oral exam: Egyptian Arabic and MSA with English technical terms. The test set is the ruler for the
speech decisions in Weeks 4–6.

| | |
|---|---|
| Version | v0.2 (13 Dec 2026). v0 was the Week 1 draft; v0.2 aligns it with the Week 2 guide (slide 10) |
| Status | **DRAFT — awaiting review by the tech lead and approval by the DPO** |
| Tech lead review | Reviewed by: ____ · Date: ____ · **PENDING** |
| DPO approval | Approval reference: ____ · Date: ____ · **PENDING — no participant may be recorded before this is filled** |
| Owner | Student 2 (speech engineer) |

## What changed from v0

| Topic | v0 (Week 1) | v0.2 (Week 2 guide) |
|---|---|---|
| File names | `SPK-007/SPK-007_S01_U003.wav` | `spk-007/spk-007_t03.wav`: speaker pseudonym + turn number, one file per speaker turn |
| Storage | `/data/speech/testset-v0` on a Spark | MinIO bucket **`speech-raw`** on the x86 server, access by role; on-site recording folder only until upload |
| Content | 4 min spontaneous · 4 min read · 2 min free talk | Read prompts and answers to course questions: the 23-turn script in `models/speech/recording-script-v0.md` |
| Week 2 target | — | 10 speakers: 5 on Tuesday 12 Jan, 5 on Wednesday 13 Jan, 2 reserves booked per day |
| Tools | Manual checklist | `record_session.py` (guided session), `check_recordings.py` (quality check), `upload_minio.py` (upload) |

## 1. Approvals needed before the first recording

1. **Tech lead** reviews this protocol (Week 1 carry-over item 12a), by Monday 11 January.
2. **DPO** approves the protocol and the recording consent form (`docs/consent-form.md`), fills the retention date and
   the withdrawal contact, and gives an approval reference. By Monday 11 January.
3. The approval reference is passed to the recording tool (`--dpo-approval-ref`). **Without it the tool refuses to record.**

If the DPO approval is late, no one is recorded: the sessions move to Wednesday/Thursday with the reserves.

## 2. Size and speakers

| Item | Target |
|---|---|
| Speakers | **30** in total (students or student-like volunteers, **18 or older**) |
| Week 2 | **10** speakers: **5 on Tuesday**, **5 on Wednesday**; **2 reserves booked for each day** |
| Per speaker | **About 10 minutes** (23 turns, about 9.5 minutes of speech plus instructions) |
| Total | **About 5 hours** for 30 speakers |
| Balance | Mix of gender (≥ 40% of each), age bands, and dialect region: **Cairo, Delta, Upper Egypt** (self-described) |
| Week 2 balance plan | `docs/speech/recording-log-week2.md` (pseudonyms only) |

## 3. Recording set-up

**Microphone.**
- The same USB headset microphone model for all speakers.
- A laptop's built-in microphone for about 10% of sessions (robustness), noted in the metadata.
- Microphone 10–15 cm from the mouth, to the side so breath does not hit it.

**Level.**
- Peaks between −12 and −6 dBFS, no clipping.
- The tool's microphone check (5 s) shows the peak, speech level, silence and clipping. It says TOO LOUD or TOO QUIET.
- Before each recording day, run `python models/speech/mic_check.py --list-devices` and `--device N` on the headset: it must say OK or LOW. On Windows, a WASAPI device that refuses 16 kHz is captured at 48 kHz and resampled to 16 kHz by the tool (fix for the Week 1 −9997 error); the saved files are still 16 kHz mono 16-bit. Below −20 dBFS peak the session is blocked (TOO QUIET) and the tool says what to change. No digital gain is ever applied.

**Rooms.** Two room types, to match real exams:
- **quiet**: office or meeting room, door closed.
- **realistic**: a lab with normal background noise.

Note the room for every session.

**Laptop.**
- Recording with `models/speech/record_session.py` on Windows or Linux. It needs `pip install -r requirements-speech.txt`.
- Recordings go to the on-site data folder (e.g. `/data/speech/raw` or an encrypted local folder). **Never a cloud-synced folder, never the Git folder.** The tool refuses a Git folder.
- No noise reduction or other processing: raw audio only.

## 4. Audio format

**WAV, 16 kHz, mono, 16-bit PCM, one file per speaker turn.** No compression, no noise reduction.
The recording tool writes exactly this format. `check_recordings.py` fails any file that differs.

## 5. File names and folders

```
<on-site data folder>/                  e.g. /data/speech/raw  (never in Git)
  metadata.csv                          one row per turn (section 6)
  spk-007/spk-007_t01.wav ... spk-007_t23.wav
  sessions/RS-20270112-007-01.json      session state (for pause/resume) and *.summary.json
MinIO: speech-raw/spk-007/spk-007_t03.wav   (same pseudonymous name, unchanged)
```

- `spk-NNN` is a pseudonym, assigned in order by the tool (`--speaker` or the next free number).
- **`spk-000` is reserved for operator rehearsals** and never used for a participant.
- `tNN` is the turn number in the recording script.
- **No personal names in file names, folder names, metadata, logs or speech.** Speakers are asked not to say their name.
- The key linking a pseudonym to a person is kept by the DPO-approved owner on paper or in a restricted on-site file, separately from the audio. It is never in Git or MinIO.

## 6. Metadata (`metadata.csv`, on site only)

Template and column dictionary: `docs/speech/metadata.example.csv` and `docs/speech/README.md`. The recording tool
fills it; `check_recordings.py` validates every value.

| Column | Example | Allowed values / format |
|---|---|---|
| file | spk-007/spk-007_t03.wav | `spk-NNN/spk-NNN_tNN.wav` |
| speaker_id | spk-007 | pseudonym only |
| session_id | RS-20270112-007-01 | `RS-YYYYMMDD-NNN-NN` |
| recording_date | 2027-01-12 | ISO date |
| session_no | 1 | 1, 2, ... (a speaker may need a second session) |
| turn | t03 | `tNN` from the script |
| item_id | AI201-LO02-B2-0004 | question item, empty for free-talk turns |
| style | read | read / spontaneous / free |
| room | quiet | quiet / realistic |
| microphone | headset | headset / laptop |
| dialect | cairo | cairo / delta / upper_egypt / other (self-described) |
| age_band | 18-24 | 18-24 / 25-34 / 35-49 / 50+ / undisclosed |
| gender | F | F / M / undisclosed (only for per-group WER) |
| consent_ref | CONSENT-2027-0012 | reference only; the form stays in the locked file |
| duration_s | 41.2 | seconds |
| validation_status | PASS | PASS / WARN / FAIL / NOT_CHECKED |
| recording_status | recorded | recorded / skipped / rehearsal |
| rerecord_required | no | yes / no |
| operator | OP-1 | operator pseudonym |
| notes | | short, no names |
| reference | (typed in Week 3) | hand transcript, section 8 |

No other personal information is collected. Age is a band, not a date of birth.

## 7. Consent workflow

1. Before the session: the speaker gets the DPO-approved consent form (`docs/consent-form.md`, Arabic and English) and time to read it.
2. The speaker signs. The operator countersigns, writes the reference (`CONSENT-2027-NNNN`) on both copies and gives one copy to the speaker.
3. The tool asks the operator to confirm the signature and type the reference. **Nothing is recorded before this step.**
4. The signed form goes to the locked cabinet or restricted on-site folder the same day. **Consent forms never go into Git or MinIO.**
5. The speaker can stop at any time. A stopped session is kept only if the speaker agrees; otherwise follow section 11.

## 8. Reference transcripts (Week 3)

Unchanged from v0:
- Typed by a native speaker **verbatim**, including dialect words (e.g. «مش», «إزاي»).
- Arabic script for Arabic words; **English terms in Latin script** as spoken (e.g. «الـ heuristic»).
- No diacritics; numbers as spoken words.
- Unclear words are marked `[غير واضح]` and excluded from WER: the evaluation removes the marker from the reference before scoring and never changes the stored transcript.
- 10% of utterances are transcribed twice by different people to measure transcriber agreement.
- WER uses the normalisation in `eval/harness/text_norm.py`. Every step can be switched off and is recorded in the results.

## 9. Quality control

`models/speech/check_recordings.py` checks every file. It only reads files; it never deletes or changes a recording. Default thresholds (all configurable):

| Check | FAIL | WARN |
|---|---|---|
| Format | not WAV / not PCM, rate ≠ 16 kHz, not mono, not 16-bit, truncated, empty | — |
| Duration | < 1 s | > 180 s (forgotten stop) |
| Silence (30 ms frames below −50 dBFS) | > 95% of frames | > 60% |
| Clipping (samples ≥ 99.9% of full scale) | > 1% of samples | > 0.1% |
| Level | — | peak < −30 dBFS, or speech RMS < −40 dBFS |
| DC offset | — | > 5% of full scale |
| File name / folder | breaks `spk-NNN_tNN.wav`, or the folder ≠ the speaker | — |
| Duplicates | identical content, or the same speaker+turn twice | — |
| Metadata | missing row, invalid value, row says recorded but the file is missing | duration differs by > 0.5 s |
| Completeness | a script turn missing (not marked skipped) | same, while a session is still in progress (`--allow-partial`) |

The thresholds are starting values from common speech-corpus practice. After the first five sessions, the tech
lead and Student 2 review them on the real reports; any change is recorded in this section.

## 10. Re-recording

- **During the session:** the tool shows each take's level, silence and clipping. A take with a warning is re-recorded by default. Rejected takes are never written to disk.
- **After the check:** a turn with FAIL gets `rerecord_required = yes`. It is re-recorded in a second session (`session_no = 2`) with the same speaker ID, only with the speaker's agreement and under the same consent.
- The failed file stays untouched until the DPO-approved owner decides; the tool never overwrites an existing turn file.

## 11. Storage, access, retention and withdrawal

**Storage and upload.**
- After the check, `upload_minio.py` uploads **only files that passed** to MinIO **`speech-raw`**.
- It uses the speech role's credentials from Student 4, through environment variables or secret files.
- It refuses a bucket with anonymous access, never overwrites an object, and verifies every upload by checksum.

**Access.** By role:
- The speech role (Student 2) reads and writes.
- The tech lead reads.
- No one else, and **no public access**.

The bucket and its policy belong to Student 3.

**Retention.** Until the end of the project, then deleted, unless the speaker agreed separately to research use. **The date is set by the DPO** and written on the consent form. PENDING.

**Withdrawal.**
- A speaker can withdraw at any time through the contact on the consent form.
- The DPO-approved owner looks up the pseudonym, then deletes that speaker's files from MinIO and the on-site folder.
- The owner marks the rows in `metadata.csv` as withdrawn (notes column) and records the date in the session log, without the name.

**Git.** Audio, consent forms, `metadata.csv`, session state files and transcripts with personal content **never go into Git**. `.gitignore` blocks them and a test fails if audio is committed.

## 12. Responsibilities

| Who | Responsibility |
|---|---|
| Student 2 | This protocol, the script and tools, booking speakers, running the sessions, the checks, the upload, the log |
| Recording operator (Student 2, or a trained teammate as OP-n) | Runs the session exactly as in section 13 |
| DPO | Approves the protocol and consent form, sets retention, handles withdrawals with the owner |
| Tech lead | Reviews the protocol; owns decisions on thresholds and re-recording policy |
| Student 3 | MinIO `speech-raw` bucket and its role policy on the x86 server |
| Student 4 | The speech role account (credentials) and the data inventory entry |
| Student 1 | The AI201 question items used in the script (team drafts, awaiting expert review) |

## 13. Session checklist (operator)

1. Room booked, quiet or realistic; door sign "recording".
2. Consent form signed (section 7); reference typed into the tool.
3. Run, for example:

   ```
   python models/speech/record_session.py --out /data/speech/raw --operator OP-1 --dpo-approval-ref <ref> --room quiet --microphone headset
   ```

4. Microphone check passes.
5. Remind the speaker: no names; take your time; you can stop at any time.
6. Record the 23 turns. Use `p` to pause; the session can be resumed later.
7. At the end, read the summary. Turns marked RE-RECORD are planned for a second session.
8. Same day: run `check_recordings.py` on the folder, then `upload_minio.py`, then update the session log.
