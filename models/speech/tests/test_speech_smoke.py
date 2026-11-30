import json

from make_test_clip import write_silence
from smoke_test import check_wav_format, run, wav_duration_s


def test_smoke_run_with_fake_transcriber(tmp_path, capsys):
    write_silence(tmp_path / "a.wav", 2.0)
    write_silence(tmp_path / "b.wav", 1.0)
    (tmp_path / "metadata.csv").write_text(
        "file,speaker_ref,reference\na.wav,SPK-01,الترتيب مش مهم هنا\nb.wav,SPK-02,جدول التجزئة أسرع\n", encoding="utf-8")
    fake = {"a.wav": "الترتيب مش مهم هنا", "b.wav": "جدول التجزئه اسرع"}  # hamza/ta-marbuta differ only -> normalised away
    res = run(tmp_path, lambda p: fake[p.name], "fake-asr")
    m = {x["name"]: x["value"] for x in res["metrics"]}
    assert m["wer"] == 0.0
    assert m["audio_duration"] == 3.0
    out = capsys.readouterr().out
    assert "a.wav" in out and "WER" in out
    json.dumps(res, ensure_ascii=False)


def test_wer_counts_errors(tmp_path):
    write_silence(tmp_path / "a.wav", 1.0)
    (tmp_path / "metadata.csv").write_text("file,reference\na.wav,واحد اتنين تلاتة اربعة\n", encoding="utf-8")
    res = run(tmp_path, lambda p: "واحد اتنين خمسة", "fake")
    assert res["items"][0]["wer"] == 0.5  # 1 substitution + 1 deletion over 4 words


def test_format_checks(tmp_path):
    write_silence(tmp_path / "ok.wav", 0.5)
    assert check_wav_format(tmp_path / "ok.wav") == []
    write_silence(tmp_path / "bad.wav", 0.5, rate=44100)
    assert check_wav_format(tmp_path / "bad.wav") == ["sample rate 44100 != 16000"]
    assert abs(wav_duration_s(tmp_path / "ok.wav") - 0.5) < 1e-6
