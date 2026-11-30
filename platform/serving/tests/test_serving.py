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


def test_smoke_test_script(server):
    script = Path(__file__).resolve().parents[1] / "smoke_test.sh"
    out = subprocess.run(["bash", str(script)], env={"BASE": server, "MODEL": MODEL_ID, "PATH": "/usr/bin:/bin"},
                         capture_output=True, text=True, check=True).stdout
    assert out.count("HTTP 200") == 2
    assert MODEL_ID in out and "== done" in out
