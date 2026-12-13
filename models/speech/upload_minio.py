"""Upload checked recordings to the MinIO bucket speech-raw (Student 2, Week 2).

    # 1. check first: the uploader only trusts a check_recordings.py JSON report
    python models/speech/check_recordings.py --input /data/speech/raw --output /data/speech/reports
    # 2. dry run: shows what would be uploaded
    python models/speech/upload_minio.py --input /data/speech/raw --report /data/speech/reports/recording-check.json --dry-run
    # 3. upload
    python models/speech/upload_minio.py --input /data/speech/raw --report /data/speech/reports/recording-check.json \
        --output /data/speech/reports

Credentials come only from the environment or from secret files (never from the command line or Git):
    MINIO_ENDPOINT            host:port of the MinIO API on the x86 server (from Student 3)
    MINIO_ACCESS_KEY  or MINIO_ACCESS_KEY_FILE    the speech role's key (from Student 4)
    MINIO_SECRET_KEY  or MINIO_SECRET_KEY_FILE
    MINIO_SECURE              true (default) or false for plain HTTP on the lab LAN
    MINIO_BUCKET              default speech-raw

Rules: only files with status PASS (or WARN with --allow-warn) in the report, and only if the file on disk still
has the SHA-256 the report recorded · object key = spk-NNN/spk-NNN_tNN.wav (pseudonymous, unchanged) ·
an object that already exists with the same SHA-256 is skipped, a different one is never overwritten ·
retries with back-off · each upload is verified by size and SHA-256 metadata · refuses a bucket whose
policy gives anonymous access · writes an upload report (JSON + CSV) · local files are never changed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from speech_common import parse_filename  # noqa: E402

DEFAULT_BUCKET = "speech-raw"
SHA_KEY = "sha256"  # stored as x-amz-meta-sha256


class UploadConfigError(RuntimeError):
    pass


def _secret(name: str, env=os.environ) -> str:
    v = env.get(name, "").strip()
    f = env.get(f"{name}_FILE", "").strip()
    if not v and f:
        try:
            v = Path(f).read_text(encoding="utf-8").strip()
        except OSError as e:
            raise UploadConfigError(f"cannot read {name}_FILE ({f}): {e.strerror}") from e
    return v


def config_from_env(env=os.environ) -> dict:
    endpoint = env.get("MINIO_ENDPOINT", "").strip()
    access, secret = _secret("MINIO_ACCESS_KEY", env), _secret("MINIO_SECRET_KEY", env)
    missing = [n for n, v in [("MINIO_ENDPOINT", endpoint), ("MINIO_ACCESS_KEY", access),
                              ("MINIO_SECRET_KEY", secret)] if not v]
    if missing:
        raise UploadConfigError("missing " + ", ".join(missing) + " (set them in the environment or *_FILE secrets)")
    if "://" in endpoint:
        raise UploadConfigError("MINIO_ENDPOINT is host:port without http(s)://")
    return {"endpoint": endpoint, "access_key": access, "secret_key": secret,
            "secure": env.get("MINIO_SECURE", "true").strip().lower() not in {"0", "false", "no"},
            "bucket": env.get("MINIO_BUCKET", DEFAULT_BUCKET).strip() or DEFAULT_BUCKET}


def make_client(cfg: dict):
    from minio import Minio  # imported here so tests and the dry run need no MinIO package

    return Minio(cfg["endpoint"], access_key=cfg["access_key"], secret_key=cfg["secret_key"], secure=cfg["secure"])


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _is_not_found(exc: Exception) -> bool:
    code = getattr(exc, "code", "") or ""
    return code in {"NoSuchKey", "NoSuchObject", "ResourceNotFound"}


def _meta(stat) -> dict:
    md = getattr(stat, "metadata", None) or {}
    return {str(k).lower().replace("x-amz-meta-", ""): v for k, v in dict(md).items()}


def bucket_is_public(client, bucket: str) -> bool:
    """True if the bucket policy grants anything to the anonymous principal '*'."""
    try:
        policy = client.get_bucket_policy(bucket)
    except Exception as e:  # noqa: BLE001
        if getattr(e, "code", "") in {"NoSuchBucketPolicy"}:
            return False
        raise
    doc = json.loads(policy) if isinstance(policy, str) else policy
    for stmt in doc.get("Statement", []):
        p = stmt.get("Principal")
        if stmt.get("Effect") == "Allow" and (p == "*" or (isinstance(p, dict) and "*" in json.dumps(p))):
            return True
    return False


def select_files(report: dict, root: Path, allow_warn: bool) -> tuple[list[dict], list[dict]]:
    """Return (to_upload, refused) from a check_recordings report."""
    ok = {"PASS", "WARN"} if allow_warn else {"PASS"}
    plan, refused = [], []
    for f in report.get("files", []):
        rel = f["file"]
        path = root / rel
        parsed = parse_filename(Path(rel).name)
        entry = {"file": rel, "check_status": f.get("status"), "sha256": f.get("sha256", "")}
        if f.get("status") not in ok:
            refused.append({**entry, "result": "not_uploaded", "reason": f"check status {f.get('status')}"})
        elif parsed is None:
            refused.append({**entry, "result": "not_uploaded", "reason": "file name breaks the convention"})
        elif not path.exists():
            refused.append({**entry, "result": "not_uploaded", "reason": "file missing on disk"})
        else:
            spk, _ = parsed
            plan.append({**entry, "path": path, "key": f"{spk}/{path.name}"})
    return plan, refused


def upload_one(client, bucket: str, item: dict, retries: int = 3, backoff_s: float = 1.0, sleep=time.sleep) -> dict:
    path: Path = item["path"]
    out = {k: v for k, v in item.items() if k != "path"}
    local_sha = sha256_file(path)
    if item.get("sha256") and local_sha != item["sha256"]:
        return {**out, "result": "not_uploaded", "reason": "file changed since it was checked: re-run the check"}
    size = path.stat().st_size
    try:
        stat = client.stat_object(bucket, item["key"])
    except Exception as e:  # noqa: BLE001
        if not _is_not_found(e):
            return {**out, "result": "error", "reason": f"stat failed: {e}"}
        stat = None
    if stat is not None:
        remote = _meta(stat).get(SHA_KEY, "")
        if remote == local_sha:
            return {**out, "result": "skipped_duplicate", "reason": "same file already in the bucket"}
        return {**out, "result": "conflict", "reason": "a different object with this name exists: not overwritten"}
    last = ""
    for attempt in range(1, retries + 1):
        try:
            client.fput_object(bucket, item["key"], str(path), content_type="audio/wav",
                               metadata={SHA_KEY: local_sha})
            stat = client.stat_object(bucket, item["key"])
            if getattr(stat, "size", None) != size or _meta(stat).get(SHA_KEY) != local_sha:
                last = "verification failed (size or checksum differs)"
            else:
                return {**out, "result": "uploaded", "reason": "", "attempts": attempt, "bytes": size}
        except Exception as e:  # noqa: BLE001 - network errors, timeouts...
            last = f"{type(e).__name__}: {e}"
        if attempt < retries:
            sleep(backoff_s * 2 ** (attempt - 1))
    return {**out, "result": "error", "reason": last, "attempts": retries}


def run(report_path: Path, root: Path, client, bucket: str, allow_warn=False, dry_run=False,
        retries=3, sleep=time.sleep) -> dict:
    report = json.loads(Path(report_path).read_text(encoding="utf-8"))
    plan, refused = select_files(report, Path(root), allow_warn)
    results = list(refused)
    if dry_run:
        results += [{**{k: v for k, v in p.items() if k != "path"}, "result": "would_upload", "reason": "dry run"}
                    for p in plan]
    else:
        if not client.bucket_exists(bucket):
            raise UploadConfigError(f"bucket {bucket} does not exist (ask Student 3)")
        if bucket_is_public(client, bucket):
            raise UploadConfigError(f"bucket {bucket} allows anonymous access: refusing to upload personal audio")
        for p in plan:
            results.append(upload_one(client, bucket, p, retries=retries, sleep=sleep))
    counts: dict[str, int] = {}
    for r in results:
        counts[r["result"]] = counts.get(r["result"], 0) + 1
    return {"tool": "upload_minio 0.1.0", "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "bucket": bucket, "dry_run": dry_run, "check_report": Path(report_path).name,
            "counts": counts, "files": sorted(results, key=lambda r: r["file"])}


def write_report(rep: dict, out_dir: Path, stem: str = "upload-report") -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    j = out_dir / f"{stem}.json"
    j.write_text(json.dumps(rep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    c = out_dir / f"{stem}.csv"
    with c.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "key", "check_status", "result", "reason", "attempts", "bytes"],
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(rep["files"])
    return [j, c]


def main(argv=None, client=None, env=os.environ) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", type=Path, required=True, help="the folder the check report was made from")
    ap.add_argument("--report", type=Path, required=True, help="check_recordings.py JSON report")
    ap.add_argument("--output", type=Path, help="folder for the upload report")
    ap.add_argument("--allow-warn", action="store_true", help="also upload files whose check status is WARN")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--retries", type=int, default=3)
    a = ap.parse_args(argv)
    try:
        bucket = env.get("MINIO_BUCKET", DEFAULT_BUCKET) or DEFAULT_BUCKET
        if not a.dry_run and client is None:
            cfg = config_from_env(env)
            bucket = cfg["bucket"]
            client = make_client(cfg)
        rep = run(a.report, a.input, client, bucket, a.allow_warn, a.dry_run, a.retries)
    except (UploadConfigError, OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for r in rep["files"]:
        print(f"{r['result']:<18}{r['file']:<32}{r.get('reason', '')}")
    print(f"\n{rep['counts']} -> bucket {rep['bucket']}{' (dry run)' if rep['dry_run'] else ''}")
    if a.output:
        for p in write_report(rep, a.output):
            print(f"report: {p}")
    return 1 if any(r["result"] in {"error", "conflict"} for r in rep["files"]) else 0


if __name__ == "__main__":
    from speech_common import utf8_console

    utf8_console()
    raise SystemExit(main())
