import json
from types import SimpleNamespace

import pytest

import upload_minio as up
from check_recordings import Thresholds, check_session, write_reports


class NotFound(Exception):
    code = "NoSuchKey"


class FakeMinio:
    """In-memory stand-in for the MinIO client (no network, no credentials)."""

    def __init__(self, public=False, fail_puts=0, corrupt=False, exists=True):
        self.objects, self.public, self.fail_puts, self.corrupt, self.exists = {}, public, fail_puts, corrupt, exists
        self.puts = 0

    def bucket_exists(self, bucket):
        return self.exists

    def get_bucket_policy(self, bucket):
        if not self.public:
            e = Exception("no policy")
            e.code = "NoSuchBucketPolicy"
            raise e
        return json.dumps({"Statement": [{"Effect": "Allow", "Principal": {"AWS": ["*"]}, "Action": ["s3:GetObject"]}]})

    def stat_object(self, bucket, key):
        if key not in self.objects:
            raise NotFound(key)
        size, sha = self.objects[key]
        return SimpleNamespace(size=size, metadata={"X-Amz-Meta-Sha256": sha})

    def fput_object(self, bucket, key, path, content_type=None, metadata=None):
        self.puts += 1
        if self.puts <= self.fail_puts:
            raise ConnectionError("network down")
        data = open(path, "rb").read()
        self.objects[key] = (len(data) - (1 if self.corrupt else 0), metadata["sha256"])


@pytest.fixture
def checked(good_session, small_script, tmp_path):
    rep = check_session(good_session, None, small_script, Thresholds())
    write_reports(rep, tmp_path / "reports", ["json"])
    return good_session, tmp_path / "reports" / "recording-check.json"


def test_uploads_only_passed_files_and_verifies(checked):
    root, report = checked
    doc = json.loads(report.read_text())
    doc["files"][1]["status"] = "FAIL"
    report.write_text(json.dumps(doc))
    c = FakeMinio()
    rep = up.run(report, root, c, "speech-raw")
    assert rep["counts"] == {"uploaded": 2, "not_uploaded": 1}
    assert set(c.objects) == {"spk-007/spk-007_t01.wav", "spk-007/spk-007_t03.wav"}


def test_second_run_skips_duplicates_and_never_overwrites(checked):
    root, report = checked
    c = FakeMinio()
    up.run(report, root, c, "speech-raw")
    rep = up.run(report, root, c, "speech-raw")
    assert rep["counts"] == {"skipped_duplicate": 3} and c.puts == 3
    c.objects["spk-007/spk-007_t01.wav"] = (10, "other")
    rep = up.run(report, root, c, "speech-raw")
    assert rep["counts"]["conflict"] == 1 and c.objects["spk-007/spk-007_t01.wav"] == (10, "other")


def test_retries_then_succeeds_and_reports_errors(checked):
    root, report = checked
    c = FakeMinio(fail_puts=2)
    rep = up.run(report, root, c, "speech-raw", retries=3, sleep=lambda s: None)
    first = next(f for f in rep["files"] if f["file"].endswith("t01.wav"))
    assert first["result"] == "uploaded" and first["attempts"] == 3
    bad = up.run(report, root, FakeMinio(corrupt=True), "speech-raw", retries=2, sleep=lambda s: None)
    assert bad["counts"] == {"error": 3}
    assert all("verification failed" in f["reason"] for f in bad["files"])


def test_refuses_public_or_missing_bucket(checked):
    root, report = checked
    with pytest.raises(up.UploadConfigError, match="anonymous"):
        up.run(report, root, FakeMinio(public=True), "speech-raw")
    with pytest.raises(up.UploadConfigError, match="does not exist"):
        up.run(report, root, FakeMinio(exists=False), "speech-raw")


def test_file_changed_after_check_is_refused(checked):
    root, report = checked
    p = root / "spk-007" / "spk-007_t01.wav"
    p.write_bytes(p.read_bytes() + b"\x00\x00")
    rep = up.run(report, root, FakeMinio(), "speech-raw")
    assert next(f for f in rep["files"] if f["file"].endswith("t01.wav"))["reason"].startswith("file changed")


def test_dry_run_needs_no_credentials(checked, tmp_path, capsys):
    root, report = checked
    code = up.main(["--input", str(root), "--report", str(report), "--dry-run", "--output", str(tmp_path / "o")], env={})
    assert code == 0 and "would_upload" in capsys.readouterr().out
    assert (tmp_path / "o" / "upload-report.csv").exists()


def test_config_from_env_and_secret_files(tmp_path):
    with pytest.raises(up.UploadConfigError, match="MINIO_ENDPOINT"):
        up.config_from_env({})
    (tmp_path / "ak").write_text("speech-role\n")
    (tmp_path / "sk").write_text("s3cr3t\n")
    cfg = up.config_from_env({"MINIO_ENDPOINT": "x86:9000", "MINIO_ACCESS_KEY_FILE": str(tmp_path / "ak"),
                              "MINIO_SECRET_KEY_FILE": str(tmp_path / "sk"), "MINIO_SECURE": "false"})
    assert cfg == {"endpoint": "x86:9000", "access_key": "speech-role", "secret_key": "s3cr3t", "secure": False,
                   "bucket": "speech-raw"}
    with pytest.raises(up.UploadConfigError, match="without http"):
        up.config_from_env({"MINIO_ENDPOINT": "http://x86:9000", "MINIO_ACCESS_KEY": "a", "MINIO_SECRET_KEY": "b"})


def test_main_missing_credentials_is_usage_error(checked, capsys):
    root, report = checked
    assert up.main(["--input", str(root), "--report", str(report)], env={}) == 2
    assert "missing MINIO_ENDPOINT" in capsys.readouterr().err
