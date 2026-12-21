"""Week 2 tests for the speech evaluation (smoke_test.py), the normalisation options and the script."""
import csv
import json

import pytest

import build_recording_script as brs
from conftest import make_wav
from harness.text_norm import NormConfig, drop_unclear_marks, normalize_arabic
from smoke_test import main, run, word_errors, write_csv
from speech_common import ITEM_RE, load_script, parse_filename, validate_metadata_row, wav_name


def test_normalisation_defaults_and_switches():
    assert normalize_arabic("أَكْبَرُ مِنْ ـــ إجابة!") == "اكبر من اجابه"
    assert normalize_arabic("إجابة", ta_marbuta_to_ha=False) == "اجابة"
    assert normalize_arabic("إجابة", NormConfig(unify_alef=False)) == "إجابه"
    assert normalize_arabic("مستشفى ٣") == "مستشفي 3"
    assert normalize_arabic("O(1) Hash") == "o 1 hash"
    ref = "الوكيل [غير واضح] العقلاني"
    assert drop_unclear_marks(ref) == "الوكيل العقلاني" and ref == "الوكيل [غير واضح] العقلاني"  # original untouched


def test_word_errors_counts_operations():
    e = word_errors("واحد اتنين تلاتة اربعة", "واحد اتنين خمسة")
    assert (e["substitutions"], e["deletions"], e["insertions"], e["ref_words"], e["wer"]) == (1, 1, 0, 4, 0.5)
    assert word_errors("", "اي حاجة")["wer"] is None
    assert word_errors("الوكيل [غير واضح] العقلاني", "الوكيل العقلاني")["wer"] == 0.0


def _clips(tmp_path, rows):
    for r in rows:
        if not r[0].startswith("missing"):
            make_wav(tmp_path / r[0], 1.0)
    lines = ["file,speaker_id,reference"] + [",".join(r) for r in rows]
    (tmp_path / "metadata.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_run_handles_missing_reference_missing_file_and_asr_failure(tmp_path):
    _clips(tmp_path, [("a.wav", "spk-001", "الذكاء الاصطناعي"), ("b.wav", "spk-001", ""),
                      ("missing.wav", "spk-002", "اي حاجة"), ("c.wav", "spk-002", "بحث")])

    def asr(p):
        if p.name == "c.wav":
            raise RuntimeError("model crashed")
        return "الذكاء الاصطناعى"

    res = run(tmp_path, asr, "fake")
    items = {i["file"]: i for i in res["items"]}
    assert items["a.wav"]["wer"] == 0.0 and items["a.wav"]["status"] == "ok"
    assert items["b.wav"]["status"] == "no_reference" and items["b.wav"]["wer"] is None
    assert items["missing.wav"]["status"] == "error" and "not found" in items["missing.wav"]["error"]
    assert "model crashed" in items["c.wav"]["error"]
    m = {x["name"]: x for x in res["metrics"]}
    assert m["wer"]["value"] == 0.0 and m["wer"]["n_clips"] == 1
    assert m["clips_failed"]["value"] == 2 and m["clips_without_reference"]["value"] == 1
    assert res["normalisation"]["ta_marbuta_to_ha"] is True
    json.dumps(res, ensure_ascii=False)
    assert all("hypothesis" not in i for i in res["items"])  # transcripts are not in the results


def test_no_reference_at_all_is_not_a_crash(tmp_path):
    _clips(tmp_path, [("a.wav", "spk-001", "")])
    res = run(tmp_path, lambda p: "كلام", "fake")
    assert "wer" not in {x["name"] for x in res["metrics"]}


def test_corpus_wer_weights_by_words(tmp_path):
    _clips(tmp_path, [("a.wav", "s", "واحد اتنين تلاتة اربعة"), ("b.wav", "s", "خمسة")])
    res = run(tmp_path, lambda p: "واحد اتنين تلاتة اربعة" if p.name == "a.wav" else "ستة", "fake")
    assert {x["name"]: x["value"] for x in res["metrics"]}["wer"] == 0.2  # 1 error / 5 words


def test_csv_output_and_hypotheses_refused_inside_git(tmp_path, monkeypatch):
    _clips(tmp_path, [("a.wav", "spk-001", "بحث")])
    res = run(tmp_path, lambda p: "بحث", "fake")
    write_csv(res, tmp_path / "out.csv")
    row = next(csv.DictReader((tmp_path / "out.csv").open(encoding="utf-8-sig")))
    assert row["wer"] == "0.0" and row["substitutions"] == "0"
    (tmp_path / "repo" / ".git").mkdir(parents=True)
    with pytest.raises(SystemExit, match="Git"):
        run(tmp_path, lambda p: "بحث", "fake", hypotheses_dir=tmp_path / "repo" / "hyp")


def test_cli_without_metadata_is_usage_error(tmp_path):
    assert main(["--clips", str(tmp_path)]) == 2


# ---------------------------------------------------------------- naming, metadata and the script
def test_naming_convention():
    assert parse_filename("spk-007_t03.wav") == ("spk-007", "t03")
    assert parse_filename("ahmed_t03.wav") is None
    assert wav_name("spk-012", "t21") == "spk-012_t21.wav"
    with pytest.raises(ValueError):
        wav_name("Ahmed", "t01")


def test_metadata_row_rules():
    from conftest import md_row

    assert validate_metadata_row(md_row("spk-007/spk-007_t01.wav")) == []
    errs = validate_metadata_row(md_row("spk-007/spk-007_t01.wav", speaker_id="spk-008", turn="t02"))
    assert any("does not match" in e for e in errs)
    errs = validate_metadata_row(md_row("spk-000/spk-000_t01.wav"))
    assert any("reserved for operator rehearsals" in e for e in errs)
    assert "missing value: consent_ref" in validate_metadata_row(md_row("spk-007/spk-007_t01.wav", consent_ref=""))


def test_recording_script_is_built_from_the_question_bank():
    doc = brs.build()
    saved = json.loads(brs.HERE.joinpath("recording-script-v0.json").read_text(encoding="utf-8"))
    assert saved == doc, "recording-script-v0.json is stale: run models/speech/build_recording_script.py"
    turns = doc["turns"]
    assert [t["turn"] for t in turns] == [f"t{i:02d}" for i in range(1, len(turns) + 1)]
    assert 8 * 60 <= doc["target_total_s"] <= 10 * 60
    course = [t for t in turns if t["item_id"]]
    for t in course:
        assert ITEM_RE.match(t["item_id"]) and t["source"] == f"course/AI201/question_bank/{t['item_id']}.json"
        item = brs.load_item(t["item_id"])
        assert item["question"]["ar"] in t["prompt_ar"]  # verbatim from the bank
    for t in turns:
        if not t["item_id"]:
            assert t["source"] == brs.TEAM_SOURCE  # free talk is labelled as team-written
    ids = [t["item_id"] for t in course]
    assert len(ids) == len(set(ids))
    outcomes = {i.split("-")[1] for i in brs.ANSWER_ITEMS}
    assert outcomes == {f"LO0{n}" for n in range(1, 8)}
    assert load_script().turn_ids == [t["turn"] for t in turns]
    assert "draft" in doc["status"]


def test_harness_does_not_crash_on_empty_references():
    """Bug fix: contract #6 allows empty reference texts; the harness used to raise ValueError."""
    import copy
    from pathlib import Path

    from harness.run import evaluate

    root = Path(__file__).resolve().parents[3]
    e = json.loads((root / "contracts/examples/eval_harness_input.v0.example.json").read_text(encoding="utf-8"))
    y = copy.deepcopy(e)
    for t in y["references"]["transcripts"]:
        t["text"] = ""
    res = evaluate([y])
    assert res["items"][0]["wer"] is None and "wer" not in {m["name"] for m in res["metrics"]}
    assert {m["name"]: m["value"] for m in evaluate([e])["metrics"]}["wer"] < 0.2  # normal case unchanged


def test_transcriber_auto_falls_back_to_cpu_int8(monkeypatch, tmp_path):
    """device=auto: CUDA float16 first, CPU int8 if CUDA is missing (no model download: WhisperModel is faked)."""
    import sys
    import types

    from smoke_test import WhisperTranscriber

    calls = []

    class FakeModel:
        def __init__(self, name, device, compute_type, cpu_threads):
            calls.append((device, compute_type))
            if device == "cuda":
                raise RuntimeError("CUDA driver not found")

        def transcribe(self, path, language, beam_size, vad_filter):
            assert language == "ar" and vad_filter
            return iter([types.SimpleNamespace(text=" مرحبا "), types.SimpleNamespace(text="بيك")]), None

    fake = types.ModuleType("faster_whisper")
    fake.WhisperModel, fake.__version__ = FakeModel, "9.9"
    monkeypatch.setitem(sys.modules, "faster_whisper", fake)
    tr = WhisperTranscriber("large-v3", device="auto")
    assert calls == [("cuda", "float16"), ("cpu", "int8")]
    assert tr.version == "faster-whisper-large-v3@9.9-cpu-int8"
    import wave

    clip = tmp_path / "x.wav"
    with wave.open(str(clip), "wb") as w:  # the transcriber now decodes the WAV itself (PyAV metadata_errors fix)
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"\x00\x00" * 1600)
    assert tr(clip) == "مرحبا بيك"
