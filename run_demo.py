"""Runs the instructor demonstration step by step. Put this file in the graduation-project folder,
open it in VS Code and press Run (or: python run_demo.py). Press Enter to go to the next step.
    python run_demo.py --no-pause     run everything without stopping (rehearsal)
It uses only the fake (mock) model server. It changes no project file and sends nothing to GitHub.
"""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
PAUSE = "--no-pause" not in sys.argv
ENV = {**os.environ, "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1"}
URL = "http://127.0.0.1:8000"
results = []


def run(args, cwd=ROOT):
    print("\n> python " + " ".join(map(str, args)), flush=True)
    return subprocess.run([str(PY), *map(str, args)], cwd=cwd, env=ENV).returncode


def step(title, say, files, commands, expect_code=0):
    print("\n" + "=" * 78 + f"\n{title}\n" + "=" * 78 + f"\nSAY: {say}", flush=True)
    code = shutil.which("code.cmd" if os.name == "nt" else "code")
    if code and files and PAUSE:
        subprocess.run([code, "-r", *[str(ROOT / f) for f in files]], cwd=ROOT, stdin=subprocess.DEVNULL)
    ok = all([run(c, cwd) == expect_code for c, cwd in commands])
    if commands:
        results.append((title, ok))
        print("\nRESULT: " + ("as expected" if ok else "NOT as expected - read the message above"))
    if PAUSE:
        input("\nPress Enter for the next step...")


def server_model():
    try:
        with urllib.request.urlopen(URL + "/v1/models", timeout=2) as r:
            return json.load(r)["data"][0]["id"]
    except Exception:
        return None


def main():
    if not (ROOT / "contracts" / "validate.py").exists():
        return "Put run_demo.py inside the graduation-project folder first."
    if not (ROOT / "docs/week3/sme-workshop-template.md").exists():
        return "The Week 3 fixes are missing here. Run: git fetch, then: git switch student1-week3-verified"
    if not PY.exists():
        print("First run: creating .venv ...", flush=True)
        subprocess.run([sys.executable, "-m", "venv", str(ROOT / ".venv")], check=True)
    if subprocess.run([str(PY), "-c", "import pytest, requests, jsonschema"], capture_output=True).returncode:
        print("Installing the project packages ...", flush=True)
        subprocess.run([str(PY), "-m", "pip", "install", "-q", "-r", "requirements.txt"], cwd=ROOT, check=True)

    mock = None
    if server_model() is None:
        mock = subprocess.Popen([str(PY), "platform/serving/mock_vllm.py", "--port", "8000"], cwd=ROOT, env=ENV)
        for _ in range(40):
            if server_model():
                break
            time.sleep(0.25)
    bad = ROOT / "demo-bad-session.json"
    try:
        if server_model() != "mock/arabic-examiner":
            return "Port 8000 is not answering as the mock server. Close the other program using it and try again."
        R = ROOT
        step("1. Everything passes", "These are the same checks GitHub runs on every change.",
             ["README.md", ".github/workflows/ci.yml"], [(["-m", "pytest"], R), (["contracts/validate.py"], R)])
        step("2. Week 1 Student 4: the agent reaches a model server",
             "This is a fake server with one fixed answer, so its speed means nothing.",
             ["platform/agent/llm_smoke.py"],
             [(["platform/agent/llm_smoke.py", "--base-url", URL + "/v1", "--model", "mock/arabic-examiner"], R)])
        rec = json.loads((ROOT / "contracts/examples/session_record.v0.example.json").read_text(encoding="utf-8"))
        rec["student_ref"] = "A real student name"
        bad.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
        step("3. Week 1 Student 4: a record with a real name is refused (FAIL is correct here)",
             "The session record accepts only a student code, never a name.",
             ["contracts/session_record.v0.schema.json"], [(["contracts/validate.py", bad.name], R)], expect_code=1)
        out = "eval/results/local-bench-mock.json"
        step("4. Week 2 Student 1: the 30-prompt benchmark (0% valid decisions is correct here)",
             "The fake server never writes the required JSON, so the checker gives it zero.",
             ["eval/benchmark/run.py", "eval/benchmark/turn_check.py", "docs/benchmark-week2.md"],
             [(["eval/benchmark/run.py", "--base-url", URL + "/v1", "--model", "mock/arabic-examiner",
                "--host-label", "laptop", "--out", out], R)])
        step("5. Week 2 Student 1: the question generator",
             "The model writes the question. Our code checks the quote, the weights and the format.",
             ["models/qgen/generate.py", "models/qgen/trial/AI201-LO03-B4/AI201-LO03-B4-0022.json"],
             [(["models/qgen/generate.py", "--cell", "AI201-LO03-B4", "--print-prompt"], R),
              (["models/qgen/item_schema.py"], R)])
        step("6. Week 3 Student 1: blueprint, course search and chat stub",
             "The experts still decide the counts, and search quality is not measured yet.",
             ["docs/week3/blueprint-grid.csv", "ingest/run.py", "ingest/README.md", "models/stubs/chat/response.json"],
             [(["-m", "pytest", "tests/test_week3_ingest.py"], R)])
        step("7. Whole project: the evaluation calculation",
             "This is one invented sample session, not our real accuracy.", ["docs/contracts-overview.md"],
             [(["-m", "harness.run", "--input", "sample_exports", "--output", "results/local-run.json"], R / "eval")])
    finally:
        bad.unlink(missing_ok=True)
        if mock:
            mock.terminate()
    print("\nSUMMARY")
    for title, ok in results:
        print(("  OK   " if ok else "  FAIL ") + title)
    return 0 if all(ok for _, ok in results) else 1


if __name__ == "__main__":
    sys.exit(main())
