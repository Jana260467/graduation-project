"""Week 3, Student 2: speech stubs, grade record v1 proposal and speech evidence counts. All data is synthetic."""
import copy
import io
import json
import socket
import sys
import wave
from pathlib import Path

import pytest
import requests
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
STUBS = ROOT / "models/stubs"
sys.path[:0] = [str(STUBS), str(STUBS / "speech")]
import mock_speech  # noqa: E402
import mock_vllm  # noqa: E402
import run_stubs  # noqa: E402
import speech_evidence as ev  # noqa: E402
from harness.grade_checks import check_grade, criterion_confidence, weighted_score  # noqa: E402
from speech_common import METADATA_COLUMNS, append_metadata, load_script  # noqa: E402
from validate import errors_for  # noqa: E402


def _json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


# ------------------------------------------------------------------ stubs
@pytest.fixture(scope="module")
def speech():
    srv, url = mock_speech.start_in_thread()
    yield url
    srv.shutdown()
    srv.server_close()


def _asr(url, name="answer-1.wav", data=None, model=mock_speech.ASR_MODEL, **kw):
    wav = mock_speech.synthetic_wav() if data is None else data
    return requests.post(f"{url}/v1/audio/transcriptions", data={"model": model}, files={"file": (name, wav)},
                         timeout=5, **kw)


def test_recognition_returns_the_committed_fixture(speech):
    r = _asr(speech)
    assert r.status_code == 200
    assert r.json() == _json("models/stubs/speech/asr-response.json")


def test_recognition_depends_only_on_the_file_name(speech):
    assert _asr(speech, "answer-2.wav").json()["text"] == mock_speech.TRANSCRIPTS["answer-2.wav"][0]
    assert _asr(speech, "other.wav").json()["text"] == mock_speech.TRANSCRIPTS["answer-1.wav"][0]
    silent = _asr(speech, "silence.wav").json()
    assert (silent["text"], silent["segments"], silent["asr_confidence"]) == ("", [], None)


def test_recognition_fills_a_valid_session_record(speech):
    session = _json("contracts/examples/session_record.v0.example.json")
    for index, name in ((2, "answer-1.wav"), (4, "answer-2.wav")):
        r = _asr(speech, name).json()
        assert session["turns"][index]["text"] == r["text"]
        session["turns"][index]["asr_confidence"] = r["asr_confidence"]
        session["versions"]["asr_version"] = r["asr_version"]
    session["versions"]["tts_version"] = mock_speech.TTS_VERSION
    assert errors_for(session) == []


def test_voice_returns_a_wav(speech):
    r = requests.post(f"{speech}/v1/audio/speech", json=_json("models/stubs/speech/tts-request.json"), timeout=5)
    assert r.status_code == 200 and r.headers["X-TTS-Version"] == mock_speech.TTS_VERSION
    with wave.open(io.BytesIO(r.content)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()) == (24000, 1, 2, 24000)


def test_speech_failures_are_clear(speech):
    assert _asr(speech, data=b"not audio").status_code == 400
    assert _asr(speech, model="nope").status_code == 404
    assert _asr(speech, headers={"X-Stub-Error": "503"}).status_code == 503
    assert requests.post(f"{speech}/v1/audio/transcriptions", json={}, timeout=5).status_code == 400
    tts = f"{speech}/v1/audio/speech"
    for body in ({"model": mock_speech.TTS_MODEL, "input": "  "}, {"model": mock_speech.TTS_MODEL}, []):
        r = requests.post(tts, json=body, timeout=5)
        assert r.status_code == 400 and r.json()["error"]["message"]
    assert requests.get(f"{speech}/nope", timeout=5).status_code == 404


def test_startup_check_passes_and_reports_a_dead_server(speech, capsys):
    chat, chat_url = mock_vllm.start_in_thread()
    try:
        assert run_stubs.report(run_stubs.check(chat_url, speech)) == 0
        with socket.socket() as s:  # a port nobody listens on
            s.bind(("127.0.0.1", 0))
            dead = f"http://127.0.0.1:{s.getsockname()[1]}"
            results = {n: ok for n, ok, _ in run_stubs.check(chat_url, dead, timeout=1)}
    finally:
        chat.shutdown()
        chat.server_close()
    assert results == {"chat health": True, "chat": True, "speech health": False, "recognition": False, "voice": False}
    assert "5/5 checks passed" in capsys.readouterr().out


def test_endpoint_list_is_valid_and_matches_the_servers():
    doc = _json("models/stubs/endpoints.stub.json")
    assert errors_for(doc) == []
    assert {s["served_model_name"] for s in doc["services"]} == {
        mock_vllm.MODEL_ID, mock_speech.ASR_MODEL, mock_speech.TTS_MODEL}


# ------------------------------------------------------------------ grading
P = "docs/contracts/proposals/grade_record.v1.proposal"


@pytest.fixture
def grading():
    return (_json(f"{P}.example.json"), _json("contracts/examples/session_record.v0.example.json"),
            _json("course/AI201/rubric.json"))


def _schema_errors(doc):
    schema = _json(f"{P}.schema.json")
    Draft202012Validator.check_schema(schema)
    return [e.message for e in Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(doc)]


def test_v1_example_is_valid_and_consistent(grading):
    assert _schema_errors(grading[0]) == []
    assert check_grade(*grading) == []


@pytest.mark.parametrize("change", [
    lambda g: g["criteria"][0].update(score=9),
    lambda g: g["criteria"][0].update(criterion_id="anything"),
    lambda g: g["criteria"][0].update(evidence_quotes=[]),
    lambda g: g["criteria"][0].pop("confidence"),
    lambda g: g.update(item_id=None),
    lambda g: g.pop("weighted_score"),
    lambda g: g.update(human_review={"reviewer_role": "examiner"}),
])
def test_v1_schema_closes_the_week2_gaps(grading, change):
    change(grading[0])
    assert _schema_errors(grading[0])


@pytest.mark.parametrize("change, expected", [
    (lambda g: g["criteria"][0]["evidence_quotes"][0].update(quote="كلام الطالب ماقالوش"), "quote is not in turn"),
    (lambda g: g["criteria"][0]["evidence_quotes"][0].update(turn_index=3), "not a student turn"),
    (lambda g: g["total"].update(score=14), "total.score"),
    (lambda g: g.update(weighted_score=0.9), "weighted_score"),
    (lambda g: g.update(confidence=0.9), "lowest criterion confidence"),
    (lambda g: g.update(session_id="SES-20270105-ZZZZZZ"), "grade is for"),
    (lambda g: g["council"]["members"][1]["criteria_scores"].update(C3=1), "needs_human_review is missing"),
    (lambda g: g["criteria"].pop(), "criteria must be exactly"),
])
def test_cross_field_problems_are_found(grading, change, expected):
    change(grading[0])
    assert any(expected in e for e in check_grade(*grading))


def test_no_answer_and_low_recognition_confidence(grading):
    grade, session, rubric = grading
    session = copy.deepcopy(session)
    session["turns"][2]["asr_confidence"] = 0.5
    assert "flag low_asr_confidence is missing" in check_grade(grade, session, rubric)
    for c in grade["criteria"]:
        c.update(score=0, evidence_quotes=[], confidence=1.0)
    for m in grade["council"]["members"]:
        m["criteria_scores"] = dict.fromkeys(("C1", "C2", "C3", "C4"), 0)
    grade.update(flags=["no_answer"], confidence=1.0, weighted_score=0, total={"score": 0, "max_score": 16})
    assert _schema_errors(grade) == [] and check_grade(grade, session, rubric) == []


def test_calculations_and_rubric_draft_percentages(grading):
    rubric = grading[2]
    assert criterion_confidence([3, 4], [0.88]) == 0.66
    text = (ROOT / "docs/week3/rubric-draft.md").read_text(encoding="utf-8")
    rows = [[c.strip() for c in line.strip("|").split("|")] for line in text.splitlines() if "«" in line and line[0] == "|"]
    assert [r[0] for r in rows] == ["0", "1", "2", "3", "4"]
    for r in rows:
        scores = dict(zip(("C1", "C2", "C3", "C4"), map(int, r[2:6])))
        assert f"{weighted_score(scores, rubric) * 100:g}%" == r[6]


# ------------------------------------------------------------------ speech evidence
TURNS = load_script().turn_ids


def _rows(spk, turns=TURNS, status="PASS", consent="CONSENT-2027-0001"):
    base = dict.fromkeys(METADATA_COLUMNS, "")
    return [{**base, "speaker_id": spk, "turn": t, "recording_status": "recorded", "validation_status": status,
             "consent_ref": consent, "duration_s": "6"} for t in turns]


def _transcripts(spk, **kw):
    return {(spk, t): {"text": "كلمة واحدة", "transcriber": "TR-1", "checked_by": "TR-2", **kw} for t in TURNS}


def test_only_full_checked_consented_sessions_count():
    rows = (_rows("spk-001") + _rows("spk-002", TURNS[:4]) + _rows("spk-003", consent="none")
            + _rows("spk-004", status="NOT_CHECKED") + _rows("spk-000"))
    s = ev.summarise(rows, TURNS)
    assert (s["full_sessions"], s["partial_sessions"], s["sessions_transcribed"]) == (1, 3, 0)


def test_a_rerecorded_turn_replaces_the_failed_one():
    rows = _rows("spk-001") + _rows("spk-001", TURNS[:1])
    rows[0]["validation_status"] = "FAIL"
    s = ev.summarise(rows, TURNS)
    assert s["full_sessions"] == 1 and s["turns"]["FAIL"] == 0
    assert ev.summarise(rows[:-1], TURNS)["full_sessions"] == 0


def test_transcripts_need_a_second_person_on_every_turn():
    t = _transcripts("spk-001", second_text="كلمة تانية")
    s = ev.summarise(_rows("spk-001"), TURNS, t)
    assert (s["sessions_transcribed"], s["sessions_checked"], s["transcriber_difference"]) == (1, 1, 0.5)
    t["spk-001", "t05"]["checked_by"] = ""
    s = ev.summarise(_rows("spk-001"), TURNS, t)
    assert (s["sessions_transcribed"], s["sessions_checked"]) == (1, 0)


def test_transcript_file_rules(tmp_path):
    assert len(ev.read_transcripts(ROOT / "docs/week3/transcripts.example.csv")) == 2
    head = "speaker_id,turn,text,transcriber,checked_by\n"
    for row, message in [("spk-001,t01,x,TR-1,TR-1\n", "different person"), ("spk-001,t01,x,Someone,\n", "never a name"),
                         ("spk-001,t01,x,TR-1,\nspk-001,t01,y,TR-1,\n", "twice")]:
        f = tmp_path / "transcripts.csv"
        f.write_text(head + row, encoding="utf-8")
        with pytest.raises(ValueError, match=message):
            ev.read_transcripts(f)


def test_command_prints_totals_only_and_refuses_git(tmp_path, capsys):
    md = tmp_path / "metadata.csv"
    append_metadata(md, _rows("spk-001", TURNS[:2]))
    assert ev.main(["--metadata", str(md)]) == 0
    out = capsys.readouterr().out
    assert "| Full consented sessions | 0 | 30 |" in out and "spk-" not in out and "CONSENT" not in out
    assert ev.main(["--metadata", str(ROOT / "docs/speech/metadata.example.csv")]) == 2
