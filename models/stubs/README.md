# Team 1 stubs for the agent runtime (Week 3)

Fixed-response servers for Ritaj's agent. They are **not models**: use them to test connections, parsing and failure
handling, never to measure quality or speed. Use synthetic input only.

**Status: draft on the v0 contracts.** Contracts v1 are not frozen yet. No v0 contract describes the recognition or
voice request and response, so the shapes below are a Student 2 proposal for the leads.

## Run

From the repository root, after `pip install -r requirements.txt`:

```bash
python models/stubs/run_stubs.py            # starts both servers, checks them, runs until Ctrl+C
python models/stubs/run_stubs.py --check    # repeatable startup check, exit code 0 when all 5 checks pass
```

If the agent runs on another machine, add `--host 0.0.0.0` on a trusted network only: the stubs have no authentication.

## Endpoints

Machine-readable list, valid against contract #3: [`endpoints.stub.json`](endpoints.stub.json).

| Service | Call | Model name | Proposed time-out | Owner |
|---|---|---|---|---|
| Chat | `POST http://127.0.0.1:8000/v1/chat/completions` | `mock/arabic-examiner` | 60 s | Student 1, see [chat](chat/README.md) |
| Recognition | `POST http://127.0.0.1:9000/v1/audio/transcriptions` | `stub/arabic-asr` | 30 s | Student 2 |
| Voice | `POST http://127.0.0.1:9000/v1/audio/speech` | `stub/arabic-tts` | 15 s | Student 2 |
| Health | `GET /health` on both ports | | 5 s | |

The time-outs are proposals to agree with Ritaj, not measurements.

## Recognition

Multipart form with `file` (WAV) and `model`. Sample response: [`speech/asr-response.json`](speech/asr-response.json).

```bash
curl -F model=stub/arabic-asr -F "file=@answer-1.wav" http://127.0.0.1:9000/v1/audio/transcriptions
```

The answer depends only on the uploaded **file name**, so a test always gets the same text:

| File name | Transcript | `asr_confidence` | Use it to test |
|---|---|---|---|
| `answer-1.wav` or any other name | First student answer of the session example | 0.88 | Normal turn |
| `answer-2.wav` | Second student answer of the session example | 0.91 | Follow-up turn |
| `low-confidence.wav` | Short fragment | 0.35 | Asking the student to repeat |
| `silence.wav` | Empty text | `null` | No speech |

No audio is committed here. Any WAV works; `mock_speech.synthetic_wav()` makes a test tone.

How the response fills the session record (contract #5):

| Response field | Session record field |
|---|---|
| `text` | `turns[].text` |
| `asr_confidence` | `turns[].asr_confidence` |
| `asr_version` | `versions.asr_version` |

## Voice

JSON body as in [`speech/tts-request.json`](speech/tts-request.json). The response is a one-second WAV tone (24 kHz,
mono, 16-bit), not speech. The `X-TTS-Version` response header fills `versions.tts_version`.

## Failure cases

| Send | Get |
|---|---|
| Header `X-Stub-Error: 503` (any 4xx or 5xx), speech server only | That status, to test a failed call |
| Unknown `model` | 404 |
| Missing `file`, not a WAV, or empty `input` | 400 |

Speech errors are JSON: `{"error": {"message": "...", "code": 400}}`.

## To confirm with the leads before v1

1. OpenAI-style audio routes for both services. The contract #3 example lists recognition as `custom-http`.
2. `asr_confidence` and `asr_version` in the response. The standard OpenAI response does not have them.
3. The ports and time-outs above.
4. The turn-decision fixture, owned by Jana Alaa and Ritaj, is not in this bundle.
