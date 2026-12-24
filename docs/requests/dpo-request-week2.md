# Request to the DPO — approval to record 10 speakers (Week 2)

Send by: **now** (needed by Monday 11 January 2027; first session Tuesday 12 January). Sender: Student 2 (Youssef Ezzat),
copy: tech lead, Student 4 (Jana Ahmed). Attach the three files listed. After the reply, put the approval reference
into `docs/recording-protocol.md` (header) and pass it to the tool with `--dpo-approval-ref`.

---

**Subject:** AI Examiner – approval to record 10 consenting speakers on 12–13 January

Dear ____,

We are the AI Examiner graduation project team (an Arabic voice oral examiner that runs on university-owned
computers only). To test speech recognition we need to record **10 adult volunteers (about 10 minutes each)** on
**Tuesday 12 and Wednesday 13 January 2027**. No one will be recorded before your approval.

Attached for your review:

1. `docs/recording-protocol.md` (v0.2): how we record, name, store and delete the recordings.
2. `docs/consent-form.md` (English and Arabic): the form each speaker signs before the microphone is switched on.
3. `docs/data-inventory-v0.md`: what personal data the project holds.

What the protocol already guarantees:

- Signed consent first; the recording tool refuses to start without a consent reference and your approval reference.
- Pseudonyms only (spk-001 …); no names in files, folders or metadata; speakers are asked not to say their name.
- Audio stays on site: the recording laptop, then a private storage bucket on the university server; never in our
  code repository or on the internet. Only scores (no audio, no transcripts) go into the repository.
- Withdrawal at any time: the speaker's files are deleted by the on-site operator.

**What we need from you, by Monday 11 January:**

| # | Question | Our proposal |
|---|---|---|
| 1 | Approval of protocol v0.2 and the consent form, with an approval reference | — |
| 2 | Retention period for the speech recordings | Until the end of the project, then deleted |
| 3 | Withdrawal contact to print on the consent form | ____ |
| 4 | Who keeps the key from pseudonym to person, and where | Student 2, on paper, locked on site |

If it is easier, 20 minutes with you in the week of 4 January would be enough.

Kind regards,
Youssef Ezzat (Student 2, speech engineer), on behalf of the AI Examiner team
