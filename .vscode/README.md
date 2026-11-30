# VS Code setup (Windows, macOS, Linux)

1. Install Python 3.11+, Git and VS Code. Open the repository folder (`File → Open Folder…`).
2. Accept the recommended extensions (Python, Docker, GitHub PRs…).
3. `Terminal → Run Task… → Setup: create venv and install`, then `Ctrl+Shift+P → Python: Select Interpreter → .venv`.
   On Windows, if VS Code does not pick `.venv` up automatically, select `.venv\Scripts\python.exe`.
4. Testing panel (beaker icon) → Run all tests. Or `Terminal → Run Task… → Test: run all tests`.
5. Run & Debug (Ctrl+Shift+D) has ready configurations: validate contracts, eval harness, mock vLLM + llm_smoke, speech rehearsal.

Visual Studio 2022 also works: `File → Open → Folder…` with the Python workload installed; use the same commands in its terminal.
