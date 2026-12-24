# AI Examiner

An Arabic voice AI oral examiner, piloted on **AI201 – Introduction to Artificial Intelligence**.
The examiner asks one question per turn by voice (Arabic, MSA or Egyptian), listens to the student, and a grading
council scores the answers with a rubric. Everything runs on two on-site NVIDIA DGX Sparks.

**Week 1 report (Word / PDF):** [docs/week1-report.docx](docs/week1-report.docx) · [docs/week1-report.pdf](docs/week1-report.pdf)

**Week 1 (3–6 Jan 2027):** every deliverable, where it lives and what is still to do on site →
[docs/week1-deliverables.md](docs/week1-deliverables.md).

**Week 2 (10–14 Jan 2027), Student 1:** interviewer-model benchmark, item schema v0, generation prompt v0 and
the course materials → [STUDENT_1_IMPLEMENTATION.md](STUDENT_1_IMPLEMENTATION.md) ·
[TESTING_REPORT.md](TESTING_REPORT.md) · [COURSE_DOCUMENTATION.md](COURSE_DOCUMENTATION.md).

## Quick start (VS Code, Windows / macOS / Linux)
```bash
git clone https://github.com/Jana260467/graduation-project.git && cd graduation-project
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest                                   # all tests should pass
python contracts/validate.py             # 6/6 contracts valid
```
Open the folder in VS Code (`code .`): tests appear in the Testing panel, and **Run and Debug** has ready-made
configurations (contracts, eval harness, mock vLLM + agent, speech rehearsal). Details: [.vscode/README.md](.vscode/README.md).

Try the whole serving path without a Spark:
```bash
python platform/serving/mock_vllm.py --port 8000          # terminal 1: fake vLLM
python platform/agent/llm_smoke.py --model mock/arabic-examiner              # terminal 2
python platform/serving/bench.py --base-url http://127.0.0.1:8000/v1 --model mock/arabic-examiner --runs 3
```

Week 2 (Student 1), also without a Spark:
```bash
python eval/benchmark/run.py --base-url http://127.0.0.1:8000/v1 --model mock/arabic-examiner \
    --host-label laptop --out eval/results/local-bench-mock.json           # 30-prompt benchmark (mock running)
python models/qgen/generate.py --cell AI201-LO03-B4 --print-prompt  # generation prompt v0 for one cell
python models/qgen/item_schema.py                                   # item schema v0 examples
python course_materials/build_lo_mapping.py --check                 # course materials match the course
```

## Repository layout
| Folder | What | Owner |
|---|---|---|
| `contracts/` | The six interface contracts (JSON Schema + example each) and `validate.py` | Tech lead (drafts: Students 1–4) |
| `course/AI201/` | Pilot course: syllabus, learning outcomes, 7 lecture units, 21-item question bank, rubric | Team 1 + experts |
| `course_materials/` | Course files index, outline, learning objectives, LO → material → question mapping, sources (generated from `course/AI201/`) | Student 1 |
| `eval/` | Evaluation harness, Arabic quality check kit, Week 2 interviewer benchmark (`eval/benchmark/`), results files | Student 1 (WER: Student 2) |
| `models/qgen/` | Item schema v0, generation prompt v0, generator, trial output | Student 1 |
| `models/speech/` | Speech smoke test (faster-whisper + WER) | Student 2 |
| `platform/serving/` | vLLM start script, smoke test, benchmark, mock server | Student 3 |
| `platform/infra/`, `platform/agent/` | LiveKit dev server, agent LLM smoke test | Student 4 |
| `docs/` | Charters, protocol, checklists, data inventory, IT agreement, paper notes | All |
| `scripts/` | `github_setup.sh` (collaborators, tracker, branch protection), `check_all.sh` (same checks as CI), `week1/` one-command scripts for each on-site day | Student 4 |

## Rules (from the Week 1 guide)
- Done = runs on the Sparks, has a test or a measured number, works through the contracts, the other team has seen it work.
- All work through pull requests. **Audio and personal data never go into Git** (`.gitignore` + a test enforce this).
- Contract changes go through the tech lead only.
