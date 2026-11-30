import os
import shutil
import subprocess
from pathlib import Path

import pytest

from bench import bench
from mock_vllm import MODEL_ID, REPLY, start_in_thread
from openai_stream import stream_chat


@pytest.fixture(scope="module")
def server():
    srv, url = start_in_thread()
    yield url
    srv.shutdown()


def test_stream_chat_measures_ttft(server):
    r = stream_chat(f"{server}/v1", MODEL_ID, [{"role": "user", "content": "hi"}])
    assert r.text == REPLY
    assert 0 < r.ttft_s <= r.total_s
    assert r.completion_tokens == len(REPLY.split())
    assert r.tokens_per_s > 0


def test_bench_writes_harness_results(server):
    res = bench(f"{server}/v1", MODEL_ID, runs=2, max_tokens=32, api_key=None)
    names = {m["name"] for m in res["metrics"]}
    assert {"ttft_median", "tokens_per_s_mean"} <= names
    assert res["subject"]["served_models"] == [MODEL_ID]


@pytest.mark.skipif(os.name == "nt", reason="smoke_test.sh is a bash script for the Sparks/Linux; on Windows bash is WSL "
                    "and cannot see Windows paths or the test server")
@pytest.mark.skipif(not (shutil.which("bash") and shutil.which("curl")), reason="needs bash and curl")
def test_smoke_test_script(server):
    script = Path(__file__).resolve().parents[1] / "smoke_test.sh"
    env = {**os.environ, "BASE": server, "MODEL": MODEL_ID}
    env.pop("VLLM_API_KEY", None)
    out = subprocess.run(["bash", str(script)], env=env, capture_output=True, text=True, check=True).stdout
    assert out.count("HTTP 200") == 2
    assert MODEL_ID in out and "== done" in out


def test_write_endpoints_fills_contract_3(server, tmp_path):
    from write_endpoints import main as write_main
    from validate import errors_for
    import json as _json
    out = tmp_path / "endpoints.json"
    assert write_main(["--base-url", f"{server}/v1", "--out", str(out)]) == 0
    doc = _json.loads(out.read_text(encoding="utf-8"))
    assert errors_for(doc) == []
    assert doc["services"][0]["served_model_name"] == MODEL_ID
    assert doc["services"][0]["limits"]["max_context_tokens"] == 32768
