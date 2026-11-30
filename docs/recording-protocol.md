# Speech test-set recording protocol v0 (Student 2)

**Purpose:** record a speech test set to measure speech-recognition accuracy (WER) on the way our students speak
in an oral exam: Egyptian Arabic and MSA with English technical terms. **Status:** draft for review on Wed 6 Jan (exit item 12).

## 1. Size and speakers
| Item | Target |
|---|---|
| Speakers | **30** (students or student-like volunteers, 18+) |
| Per speaker | **about 10 minutes** of speech |
| Total | **about 5 hours** of audio |
| Balance | ≥ 40% of each gender; mix of Cairo / Delta / Upper Egypt accents; record each speaker's self-described dialect |
| Content mix per speaker | 4 min answering AI201 oral questions (spontaneous) · 4 min reading AI201 question-bank items and answers (read) · 2 min free talk about their studies |

Week 1 pilot: **3 clips** from 3 speakers (≈1 minute each), only after DPO approval — they test this protocol.

## 2. Rooms and equipment
- Two room types, to match real exams: **quiet room** (office/meeting room, door closed) and **realistic room**
  (lab with normal background noise). Note the room for every session.
- Same USB headset microphone model for all speakers + a laptop's built-in microphone for 10% of sessions (robustness).
- Microphone 10–15 cm from the mouth; check input level (peaks −12 to −6 dBFS, no clipping).

## 3. Audio format
**WAV, 16 kHz, mono, 16-bit PCM** (what the speech models use). No compression, no noise reduction.
`models/speech/smoke_test.py` checks the format and warns if a clip differs.

## 4. File names and folder layout (on site only)
```
/data/speech/testset-v0/                 <- on the project storage, NEVER in Git
  metadata.csv
  SPK-007/SPK-007_S01_U003.wav          <- speaker, session, utterance number
  ...
```
- `SPK-nnn` is a pseudonym. The key linking pseudonyms to names is kept by the DPO-approved owner, separately.

## 5. metadata.csv
| Column | Example | Notes |
|---|---|---|
| file | SPK-007/SPK-007_S01_U003.wav | relative path |
| speaker_ref | SPK-007 | pseudonym only |
| session | S01 | |
| room | quiet / realistic | |
| microphone | headset / laptop | |
| style | spontaneous / read / free | |
| dialect | Cairene / Delta / Saidi / other | self-described |
| gender | F / M / undisclosed | for per-group WER only |
| item_id | AI201-LO03-B4-0009 | question answered, if any |
| duration_s | 41.2 | |
| reference | (typed transcript) | see §6 |
| transcriber | T1 | |
| consent_ref | CONSENT-2027-0012 | form stays in the locked file |

## 6. Reference transcripts
- Typed by a native speaker **verbatim**: write what was said, including dialect words (e.g. «مش», «إزاي»).
- Arabic script for Arabic words; **English terms in Latin script** as spoken (e.g. «الـ heuristic»).
- No diacritics; numbers as spoken words; mark unclear words as `[غير واضح]` and exclude them from WER.
- 10% of utterances transcribed twice by different people to measure transcriber agreement.
- WER is computed after the normalisation in `eval/harness/text_norm.py` (no punctuation/diacritics, unified alef forms).

## 7. Consent and data protection
- Signed **informed consent** before recording: purpose (testing speech recognition for the AI Examiner research),
  storage on site, retention (until the end of the project, then deleted), right to withdraw anytime, no effect on grades.
- Consent forms are filed on site (locked cabinet / restricted folder), referenced only by `consent_ref`.
- Audio, transcripts with personal content, and the pseudonym key **never go into Git** (the repository's `.gitignore`
  blocks audio files and a test fails if one is committed).
- Listed in the [data inventory](data-inventory-v0.md).

## 8. Session checklist (for the recorder)
1. Consent signed and checked. 2. Room and microphone noted. 3. Level check (10 s). 4. Record items in order.
5. Listen back to the first 5 s of each file. 6. Fill metadata.csv the same day. 7. Back up to the approved target.

**Reviewed by:** ____ · **Agreed on:** ____
