# Voice server starting point (Student 4, Tue 5 Jan afternoon)

```bash
./platform/infra/livekit-dev.sh                       # LiveKit server in dev mode on Spark 1 (ports 7880-7882)
python platform/agent/llm_smoke.py --base-url http://127.0.0.1:8000/v1 --model <model id> \
  | tee platform/agent/llm_smoke-output-2027-01-05.txt
```
Done when it prints a reply from Spark 1 and the time to first token. Commit the saved output by PR.
`rehearsal-output-mock.txt` shows the expected shape (run against the mock server).
Next (Week 2): a LiveKit Agents worker that joins the exam room, sends student speech to ASR and the transcript to this LLM endpoint.
