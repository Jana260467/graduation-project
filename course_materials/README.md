# Course materials (AI201 – Introduction to Artificial Intelligence)

Everything about the course the AI Examiner is built on, in one place. The full explanation is in
[COURSE_DOCUMENTATION.md](../COURSE_DOCUMENTATION.md).

| Folder | What is in it |
|---|---|
| [01_original_course_files/](01_original_course_files/README.md) | Where the original course files are, where they came from, and an inventory of all 35 files with SHA-256 |
| [02_course_outline/](02_course_outline/course-outline.md) | 12-week schedule, 7 units, every section of the lecture notes, AIMA reading |
| [03_learning_objectives/](03_learning_objectives/learning-objectives.md) | LO01–LO07 with Bloom level, unit and lecture file (`.md` and `.json`) |
| [04_lo_mapping/](04_lo_mapping/lo-mapping.md) | Each objective → lecture sections → question-bank items → benchmark prompts → generated items, plus the issues found (`.md` and `.json`) |
| [05_sources_references/](05_sources_references/sources.md) | Textbook, supporting material, papers, and what is still missing |

Folders 01 (inventory), 02, 03 and 04 are **generated** from the course files by
[build_lo_mapping.py](build_lo_mapping.py), so they cannot drift from the course:

```bash
python course_materials/build_lo_mapping.py          # rebuild after changing anything in course/AI201/
python course_materials/build_lo_mapping.py --check  # CI and the tests run this
```
