import json

from llm_smoke import main
from mock_vllm import MODEL_ID, REPLY, start_in_thread


def test_llm_smoke_prints_reply_and_ttft(tmp_path, capsys):
    srv, url = start_in_thread()
    try:
        out_file = tmp_path / "agent.json"
        assert main(["--base-url", f"{url}/v1", "--model", MODEL_ID, "--results", str(out_file)]) == 0
    finally:
        srv.shutdown()
    out = capsys.readouterr().out
    assert REPLY in out and "TTFT" in out and out.strip().endswith("OK")
    assert json.loads(out_file.read_text(encoding="utf-8"))["component"] == "agent_smoke_test"


def test_llm_smoke_fails_cleanly_when_server_down(capsys):
    assert main(["--base-url", "http://127.0.0.1:9/v1", "--model", "x"]) == 1
    assert "FAILED" in capsys.readouterr().out
