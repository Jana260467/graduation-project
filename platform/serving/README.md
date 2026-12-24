# Model serving on Spark 1 (Student 3, Tue 5 Jan by noon — exit item 9)

| File | Use |
|---|---|
| `start_vllm.sh` | Start vLLM in NVIDIA's container on Spark 1 (per build.nvidia.com/spark/vllm) |
| `smoke_test.sh` | From **another machine**: `/health`, `/v1/models`, one chat request. Save the output with `tee` |
| `bench.py` | Serving numbers: TTFT, tokens/s, GPU memory → harness results file |
| `openai_stream.py` | Small streaming client used by `bench.py` and the agent smoke test |
| `mock_vllm.py` | Fake OpenAI-compatible server for rehearsal and tests (no GPU) |
| `rehearsal-output-mock.txt` | What a passing smoke test looks like (run against the mock, not Spark 1) |

```bash
# on Spark 1
MODEL=Qwen/Qwen3-32B VLLM_API_KEY=<secret> ./platform/serving/start_vllm.sh
docker logs -f vllm-interviewer            # wait for "Application startup complete"
nvidia-smi                                 # memory after loading (record it)
python platform/serving/bench.py --base-url http://127.0.0.1:8000/v1 --model Qwen/Qwen3-32B --out eval/results/serving-spark1.json

# on another machine (laptop on the lab LAN)
BASE=http://<spark-1 address>:8000 MODEL=Qwen/Qwen3-32B VLLM_API_KEY=<secret> \
  ./platform/serving/smoke_test.sh | tee platform/serving/smoke-output-2027-01-05.txt
```
Then fill contract #3 (`contracts/examples/model_endpoints.v0.example.json`) with the real address and model.

For the Week 2 managed service and model handoff, see [Spark 1 model serving](week2.md).
