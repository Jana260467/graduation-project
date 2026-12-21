"""Tests for the Week 1 microphone fix: 16 kHz refusal (PaErrorCode -9997) and too-quiet input.

No real microphone: a fake `sounddevice` module plays the part of PortAudio, with devices that accept or refuse
given rates exactly like Windows MME (any rate), WASAPI (48 kHz only) and a broken WDM-KS entry (nothing).
"""
import sys
import types

import numpy as np
import pytest

import audio_input as ai
import mic_check
import record_session as rs


class FakePortAudioError(Exception):
    pass


def fake_sd(devices, tone_db=-9.0, freq=440.0):
    """devices: list of (name, host_api, max_in, default_rate, accepted_rates or None for any)."""
    hostapis = sorted({d[1] for d in devices})
    sd = types.SimpleNamespace(PortAudioError=FakePortAudioError, opened=[])

    def info(i):
        name, host, max_in, rate, _ = devices[i]
        return {"name": name, "hostapi": hostapis.index(host), "max_input_channels": max_in,
                "default_samplerate": float(rate)}

    def query_devices(device=None, kind=None):
        if device is None and kind is None:
            return [info(i) for i in range(len(devices))]
        if device is None:
            return info(0)
        if isinstance(device, int) and 0 <= device < len(devices):
            return info(device)
        raise ValueError(f"No input device matching {device!r}")

    def check_input_settings(device=None, samplerate=None, channels=None, dtype=None):  # noqa: ARG001
        accepted = devices[device or 0][4]
        if accepted is not None and samplerate not in accepted:
            raise FakePortAudioError("Invalid sample rate [PaErrorCode -9997]")

    def rec(frames, samplerate, channels, dtype, device):  # noqa: ARG001
        sd.opened.append(samplerate)
        t = np.arange(frames) / samplerate
        amp = 10 ** (tone_db / 20)
        return (amp * np.sin(2 * np.pi * freq * t) * 32767).astype(np.int16)[:, None]

    sd.query_devices = query_devices
    sd.query_hostapis = lambda i: {"name": hostapis[i]}
    sd.check_input_settings = check_input_settings
    sd.rec = rec
    sd.wait = lambda: None
    return sd


LAPTOP = [
    ("Microphone Array (Realtek)", "MME", 2, 44100, None),            # 0: MME resamples in Windows -> 16k direct
    ("Headset Microphone (USB)", "Windows WASAPI", 1, 48000, {48000}),  # 1: WASAPI shared mode: 48k only
    ("Microphone Array (WDM)", "Windows WDM-KS", 2, 48000, set()),      # 2: refuses everything
    ("Speakers (Realtek)", "MME", 0, 48000, None),                     # 3: output only
    ("Microsoft Sound Mapper - Input", "MME", 2, 44100, None),         # 4: virtual entry, never recommended
    ("Stereo Mix (Realtek HD Audio Stereo input)", "Windows WDM-KS", 2, 48000, {48000}),  # 5: loopback
]


@pytest.fixture
def patch_sd(monkeypatch):
    def apply(sd):
        monkeypatch.setitem(sys.modules, "sounddevice", sd)
        return sd
    return apply


# ---------------------------------------------------------------- resampling
@pytest.mark.parametrize("src", [48000, 44100, 32000, 22050])
def test_resample_keeps_tone_frequency_level_and_length(src):
    t = np.arange(src * 2) / src
    x = (0.5 * np.sin(2 * np.pi * 1000 * t) * 32767).astype(np.int16)
    y = ai.resample_to(x, src, 16000)
    assert y.dtype == np.int16 and abs(len(y) - 32000) <= 1
    mid = y[2000:-2000].astype(float) / 32768
    spec = np.abs(np.fft.rfft(mid * np.hanning(len(mid))))
    peak_hz = np.argmax(spec) * 16000 / len(mid)
    assert abs(peak_hz - 1000) < 5
    assert abs(20 * np.log10(np.max(np.abs(mid))) - 20 * np.log10(0.5)) < 0.3  # level kept within 0.3 dB


def test_resample_removes_content_above_8k_no_aliasing():
    src = 48000
    t = np.arange(src) / src
    x = (0.5 * np.sin(2 * np.pi * 11000 * t) * 32767).astype(np.int16)  # would alias to 5 kHz if not filtered
    y = ai.resample_to(x, src, 16000).astype(float)[1000:-1000] / 32768
    assert np.max(np.abs(y)) < 0.005  # more than 40 dB down


def test_numpy_fallback_matches_scipy_when_available():
    scipy_signal = pytest.importorskip("scipy.signal")
    rng = np.random.default_rng(0)
    x = rng.normal(0, 0.1, 44100)
    ours = ai._resample_poly_numpy(x, 160, 441)
    ref = scipy_signal.resample_poly(x, 160, 441)
    assert len(ours) == len(ref)
    assert np.max(np.abs(ours[200:-200] - ref[200:-200])) < 0.01


# ---------------------------------------------------------------- device plan
def test_plan_opens_16k_directly_when_the_device_accepts_it():
    plan = ai.plan_capture(fake_sd(LAPTOP), 0)
    assert plan.capture_rate == 16000 and not plan.resampled


def test_plan_falls_back_to_48k_on_wasapi_instead_of_crashing():
    plan = ai.plan_capture(fake_sd(LAPTOP), 1)
    assert plan.capture_rate == 48000 and plan.resampled and "resampled to 16 kHz" in plan.describe()


def test_plan_on_a_dead_device_names_the_usable_ones():
    with pytest.raises(RuntimeError) as e:
        ai.plan_capture(fake_sd(LAPTOP), 2)
    msg = str(e.value)
    assert "Usable input devices" in msg and "0 (" in msg and "1 (" in msg and "2 (" not in msg


def test_device_table_marks_usable_and_recommends_one():
    rows = ai.input_devices(fake_sd(LAPTOP))
    assert [r["index"] for r in rows] == [0, 1, 2, 4, 5]  # output-only device left out
    assert [r["usable"] for r in rows] == [True, True, False, True, True]
    assert [r["index"] for r in rows if r.get("recommended")] == [1]  # real WASAPI mic, not the Sound Mapper
    table = ai.format_device_table(rows)
    assert "48000 -> 16k" in table and "NOT USABLE" in table and "recommended" in table


# ---------------------------------------------------------------- level verdicts
def stats(peak, silence=20.0, clip=0.0):
    return {"peak_dbfs": peak, "speech_rms_dbfs": peak - 12, "silence_pct": silence, "clipping_pct": clip}


def test_week1_rehearsal_level_is_blocked_with_advice():
    verdict, advice = ai.level_verdict(stats(-25.3, silence=79))  # the real Week 1 clip
    assert verdict == "TOO QUIET"
    assert any("13 dB below" in a for a in advice) and any("headset" in a for a in advice)


@pytest.mark.parametrize("peak,expected", [(-9.0, "OK"), (-15.0, "LOW"), (-21.0, "TOO QUIET"),
                                           (-120.0, "NO SIGNAL")])
def test_level_verdicts(peak, expected):
    assert ai.level_verdict(stats(peak))[0] == expected


def test_clipping_is_too_loud():
    assert ai.level_verdict(stats(-0.1, clip=2.0))[0] == "TOO LOUD"


# ---------------------------------------------------------------- recorder and tools end to end (fake PortAudio)
def test_recorder_on_wasapi_returns_16k_audio(patch_sd):
    sd = patch_sd(fake_sd(LAPTOP, tone_db=-9))
    rec = rs.SoundDeviceRecorder(1)
    audio = rec.record_seconds(1.0)
    assert sd.opened == [48000]
    assert audio.dtype == np.int16 and abs(len(audio) - 16000) <= 1


def test_recorder_unknown_device_gives_clear_error(patch_sd):
    patch_sd(fake_sd(LAPTOP))
    with pytest.raises(RuntimeError, match="not found"):
        rs.SoundDeviceRecorder(9)


def test_mic_check_cli_ok_and_quiet(patch_sd, capsys):
    patch_sd(fake_sd(LAPTOP, tone_db=-9))
    lines = []
    assert mic_check.run(["--device", "1", "--seconds", "1", "--countdown", "0"], say=lines.append) == 0
    assert any("-> OK" in s for s in lines) and any("48000 Hz, resampled" in s for s in lines)
    patch_sd(fake_sd(LAPTOP, tone_db=-26))
    lines = []
    assert mic_check.run(["--device", "1", "--seconds", "1", "--countdown", "0"], say=lines.append) == 1
    assert any("TOO QUIET" in s for s in lines)


def test_mic_check_cli_lists_devices(patch_sd):
    patch_sd(fake_sd(LAPTOP))
    lines = []
    assert mic_check.run(["--list-devices"], say=lines.append) == 0
    assert "recommended" in lines[0]


def test_mic_check_save_wav_refuses_git(tmp_path, patch_sd):
    patch_sd(fake_sd(LAPTOP))
    (tmp_path / ".git").mkdir()
    lines = []
    assert mic_check.run(["--device", "0", "--save-wav", str(tmp_path / "x.wav")], say=lines.append) == 2


def test_mic_check_save_wav_writes_16k(tmp_path, patch_sd):
    import wave

    patch_sd(fake_sd(LAPTOP, tone_db=-9))
    out = tmp_path / "rehearsal" / "check.wav"
    assert mic_check.run(["--device", "1", "--seconds", "1", "--countdown", "0", "--save-wav", str(out)], say=lambda s: None) == 0
    with wave.open(str(out)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (16000, 1, 2)


def test_session_records_capture_plan_and_override(tmp_path, patch_sd):
    """A whole rehearsal session on the WASAPI headset: opens at 48 kHz, saves 16 kHz files, state says so."""
    import json

    patch_sd(fake_sd(LAPTOP, tone_db=-26))  # too quiet first
    out = tmp_path / "data"
    answers = iter(["cairo", "", "", "", "c"] + ["q"])  # dialect, age, gender, mic Enter, override, then quit
    lines = []
    code = rs.main(["--out", str(out), "--rehearsal", "--operator", "OP-1", "--room", "quiet",
                    "--microphone", "headset", "--device", "1"], ask=lambda p: next(answers), say=lines.append)
    assert code == 4  # stopped by the operator
    state = json.loads(next((out / "sessions").glob("RS-*.json")).read_text(encoding="utf-8"))
    assert "48000 Hz, resampled to 16 kHz" in state["capture"]
    assert state["mic_check"]["verdict"] == "TOO QUIET" and state["mic_check"]["override"] is True
    assert not list(out.glob("spk-000/*.wav"))


# ---------------------------------------------------------------- Week 1 carry-over: references for the first WER
def test_week1_references_from_read_turns(tmp_path):
    import csv

    import week1_references as w1
    from speech_common import SCRIPT_PATH

    root = tmp_path / "week1"
    (root / "spk-000").mkdir(parents=True)
    for t in ("t01", "t03", "t04"):
        rs.write_wav(root / "spk-000" / f"spk-000_{t}.wav", np.zeros(16000, dtype=np.int16))
    out = w1.build(root, ["t01", "t03", "t04"], script_path=SCRIPT_PATH)
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    assert [r["turn"] for r in rows] == ["t01", "t03", "t04"]
    assert rows[0]["reference"].startswith("النهارده") and "«" not in rows[0]["reference"]
    assert all((out.parent / r["file"]).exists() for r in rows)
    with pytest.raises(ValueError, match="only read turns"):
        w1.build(root, ["t02"], script_path=SCRIPT_PATH)


def test_smoke_test_passes_samples_not_a_path(tmp_path):
    """The Week 1 laptop failed with PyAV 'metadata_errors': the transcriber must hand faster-whisper an array."""
    import smoke_test as st

    wav = tmp_path / "a.wav"
    rs.write_wav(wav, (0.5 * np.sin(np.arange(16000) / 5) * 32767).astype(np.int16))
    x = st.read_wav_float(wav)
    assert x.dtype == np.float32 and len(x) == 16000 and 0.4 < float(np.max(np.abs(x))) <= 0.5

    seen = {}

    class FakeModel:
        def transcribe(self, audio, **kw):
            seen["audio"] = audio
            return iter([types.SimpleNamespace(text=" مرحبا ")]), None

    t = st.WhisperTranscriber.__new__(st.WhisperTranscriber)
    t.model, t.language, t.beam_size = FakeModel(), "ar", 5
    assert t(wav) == "مرحبا"
    assert isinstance(seen["audio"], np.ndarray)
