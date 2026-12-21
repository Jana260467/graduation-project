# Speech (Student 2)

Speech test set and speech-recognition evaluation for the AI Examiner. Rules: [`docs/recording-protocol.md`](../../docs/recording-protocol.md) (v0.2).
Day-to-day workflow and metadata columns: [`docs/speech/README.md`](../../docs/speech/README.md).

| File | What it does |
|---|---|
| `speech_common.py` | The shared rules: file names `spk-NNN_tNN.wav`, metadata columns and allowed values, script loading, Git guard |
| `build_recording_script.py` | Builds `recording-script-v0.json` / `.md` (23 turns, ~9.5 min of speech) from `course/AI201/question_bank/` |
| `record_session.py` | Guided recording session for the operator (consent gate, pseudonymous ID, mic check, one WAV per turn, pause/resume, metadata, check, summary) |
| `audio_input.py` | Microphone helpers: opens the device at 16 kHz or at a rate it accepts and resamples to 16 kHz; device table; level verdict with advice |
| `mic_check.py` | Stand-alone 5 s microphone check (nothing saved by default): device table, level verdict, fix advice |
| `check_recordings.py` | Read-only audio and metadata quality check; PASS/WARN/FAIL; JSON + CSV reports; configurable thresholds |
| `upload_minio.py` | Uploads checked PASS files to MinIO `speech-raw`; verifies; never overwrites; credentials from env/secret files |
| `smoke_test.py` | faster-whisper transcription + WER with jiwer: per-clip S/D/I, configurable Arabic normalisation, JSON + CSV |
| `make_test_clip.py` | Week 1 rehearsal clip (silence) for the smoke test |

## Install

```bash
pip install -r requirements.txt                          # checks, tests, WER
pip install -r requirements-speech.txt                   # recording laptop / Spark 2: faster-whisper, sounddevice, minio
```

`sounddevice` needs PortAudio. The Windows and macOS wheels include it; on Ubuntu run `sudo apt install libportaudio2`.

## Microphone check and the Week 1 microphone problem

The Week 1 rehearsal failed on the microphone in two ways. Both are fixed in `audio_input.py`:

| Problem seen | Cause | Fix |
|---|---|---|
| `Invalid sample rate [PaErrorCode -9997]`, session stopped | Windows WASAPI / WDM-KS inputs only open at their own rate (48 kHz) | The tool opens 16 kHz when the device accepts it; otherwise it captures at the device's rate and resamples to 16 kHz (anti-aliasing polyphase filter). Files are still WAV 16 kHz mono 16-bit. The session state records which way was used. |
| Built-in microphone too quiet: peak −25.3 dBFS, WER 100% | Laptop array far from the mouth, input volume low | The microphone check now blocks below −20 dBFS peak (TOO QUIET), says how many dB are missing and what to change. No digital gain is added: the protocol forbids processing. Use the USB headset. |

Before any session, on the recording laptop:

```bash
python models/speech/mic_check.py --list-devices        # pick the row marked "recommended" (the USB headset)
python models/speech/mic_check.py --device N            # must say OK (or LOW); TOO QUIET -> follow the advice
```

Then record the three Week 1 carry-over clips as an operator rehearsal (own voice only) and run the first WER.
In the session record t01, skip t02 (`s`, it is a free answer), record t03 and t04, then quit (`q`):

```bash
python models/speech/record_session.py --out D:/speech/week1 --rehearsal --operator OP-1 --room quiet --microphone headset --device N
python models/speech/week1_references.py --root D:/speech/week1 --turns t01 t03 t04     # read text = reference
python models/speech/smoke_test.py --clips D:/speech/week1/week1-wer --threads 2 --out eval/results/speech-smoke-week1.json
```

`--threads 2`: 4 threads ran out of memory on the 15.7 GB laptop. The reference for a read turn is the script text the
speaker read; hand transcripts (protocol section 8) replace it for the real test set in Week 3.

| File | What it does |
|---|---|
| `week1_references.py` | Writes `week1-wer/metadata.csv` for the Week 1 clips with the read script text as reference |

## Speech recognition and WER (Week 1 test, extended)

```bash
# clips + metadata.csv (columns file,reference; speaker_id optional) live ON SITE, never in Git
python models/speech/smoke_test.py --clips /data/speech/week1 --out eval/results/speech-smoke-spark2.json
python models/speech/smoke_test.py --clips /data/speech/eval-set --device auto --csv eval/results/speech-week2.csv
python models/speech/smoke_test.py --clips ... --norm-off ta_marbuta_to_ha alef_maqsura_to_ya   # stricter WER
```

- `--device auto` tries CUDA float16, then falls back to CPU int8. The default is CPU int8, as in the Week 1 guide.
- Output per clip: audio seconds, processing seconds, real-time factor, WER, substitutions/deletions/insertions, status (`ok`, `no_reference`, `error`).
- A clip without a reference is transcribed but left out of WER. A missing or broken clip is reported, not fatal.
- Normalisation (`eval/harness/text_norm.py`, `NormConfig`) is written into the results file. The reference text is never changed; `[غير واضح]` markers are skipped for scoring only.
- Only scores are saved. ASR transcripts are written only with `--save-hypotheses DIR`, and only outside Git.

## Tests

```bash
pytest models/speech eval      # no microphone, no MinIO, no model download needed
```

The tests use **synthetic tones generated inside the tests**: never participant audio.
- A fake recorder stands in for the microphone.
- A fake MinIO client stands in for the server.
- A fake WhisperModel tests the GPU→CPU fallback.

A real faster-whisper run needs the model download from Hugging Face, so it runs on the Spark or a laptop.
