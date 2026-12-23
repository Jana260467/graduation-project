# Chat stub handoff (Week 3, Student 1)

This folder documents the local chat rehearsal fixture. It reuses the repository's existing OpenAI-compatible mock server at `platform/serving/mock_vllm.py`; it does not add a second server or represent a real model.

## Start

From the repository root:

```powershell
python platform/serving/mock_vllm.py --host 127.0.0.1 --port 8000
```

The server provides `GET /health`, `GET /v1/models`, and `POST /v1/chat/completions`. The fixed Arabic reply is intentionally independent of the request. Use it to test connectivity and client parsing only, never to measure quality or make a model choice.

## Sample exchange

- [`request.json`](request.json): synthetic OpenAI chat request using the mock model ID.
- [`response.json`](response.json): the corresponding fixed mock completion.

## Contract boundary

The sample is the existing v0 OpenAI chat shape. The endpoint registry is [contract #3](../../../contracts/model_endpoints.v0.schema.json); its example contains proposed values and is not proof of a live endpoint. Do not edit frozen contract files or claim v1 compliance until the tech lead and both leads agree the v1 interfaces. Recognition and voice fixtures belong with Student 2, and turn-decision integration is shared with Student 3.
