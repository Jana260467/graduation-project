# Week 2 guide for the subject experts (about 2 hours)

*Prepared by Student 1. Students prepare the sheets; **only the experts fill in scores and decisions** (Week 2
guide). Please do not write full names in the sheets: use a role or initials such as SME-1.*

## Task 1 — Blind Arabic scoring of the interviewer models (≈ 90 min, Tue evening or Wed morning)

You receive `blind-sheet-week2.csv` (opens in Excel). Each row is one answer an AI examiner model gave to one
exam situation from AI201. The models are called **A, B and C** only, and the rows are shuffled; you are not told
which model is which.

For each row, read the `prompt` (the course passage, the question, what the student said, and what the examiner
had to do) and the `answer`, then write in **`arabic_1_5`** one whole number:

| Score | Meaning (Arabic quality of the examiner's turn) |
|---|---|
| 5 | Natural, correct Arabic in the requested variety (MSA or Egyptian); one clear question; does exactly what was asked; would be fine to say aloud to a student |
| 4 | Good; a small slip (one awkward phrase, slightly too long) |
| 3 | Acceptable but clearly imperfect (stiff wording, wrong variety in places, or a second question) |
| 2 | Hard to use: errors in Arabic or meaning, gives away the answer, or ignores the task |
| 1 | Unusable: not Arabic, wrong content, or off-task |

Some answers are a JSON object (the machine format the voice agent reads); score the Arabic in its
`"utterance"` text. Use `expert_comment` for anything worth noting. Return the sheet to Student 1; the key that
says which model is A, B or C is opened only after the sheet comes back.

| | |
|---|---|
| ٥ | عربية طبيعية وصحيحة باللهجة المطلوبة (فصحى أو مصرية)، سؤال واحد واضح، تنفيذ دقيق للمطلوب |
| ٤ | جيدة مع هفوة صغيرة |
| ٣ | مقبولة مع عيوب واضحة (صياغة متكلفة، خلط في اللهجة، أو سؤالان) |
| ٢ | صعبة الاستخدام: أخطاء لغوية أو في المعنى، أو كشف الإجابة، أو تجاهل المطلوب |
| ١ | غير صالحة: ليست عربية أو محتوى خاطئ |

## Task 2 — Review of the draft question items (≈ 30 min)

You receive `item-review-sheet.csv`: 8 draft items (2 schema examples and 6 trial items generated with prompt
v0). For each item fill in:

* **`decision_approve_revise_reject`**: `approve` (ready for exam use), `revise` (good idea, needs changes:
  write them in the comment), or `reject`.
* **`bloom_ok_yes_no`**: does the question really test the stated Bloom level? An item can only be approved
  with `yes`.
* **`expert_comment`**: corrections, especially to the Arabic wording and the expected points.

Student 1 applies your decisions with `python models/qgen/review_sheet.py apply <sheet> --reviewer SME-1`; the
item files then record your role and the date.

## Task 3 — Course material handover (Tuesday)

Please send your syllabus and learning outcomes, lecture notes and slides, and past exams with model answers
(student names removed) to Student 4, who files them in `docs/course/` with their source names. They will be
compared with the project's AI201 package (`course/AI201/`), which the team wrote from the AIMA textbook. Please
also tell us whether the four items flagged in `course_materials/04_lo_mapping/lo-mapping.md` (above their
outcome's Bloom level) should change, or the outcomes should.
