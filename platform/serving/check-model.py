"""Verify health and the active model from Student 1's benchmark client."""
import argparse
import json
from pathlib import Path
from urllib.request import Request, urlopen


def check(base_url, secret_file, model):
    base_url = base_url.rstrip("/")
    key = secret_file.read_text(encoding="utf-8").strip()
    if not key:
        raise SystemExit("vLLM key file is empty")
    with urlopen(base_url + "/health", timeout=10) as reply:
        if reply.status != 200:
            raise SystemExit(f"Unexpected health status {reply.status}")
    request = Request(base_url + "/v1/models", headers={"Authorization": "Bearer " + key})
    with urlopen(request, timeout=10) as reply:
        ids = [entry["id"] for entry in json.load(reply)["data"]]
    if ids != [model]:
        raise SystemExit(f"Expected only {model!r}, got {ids!r}")
    print(json.dumps({"health": 200, "active_model": model}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Spark 1 base URL with no /v1 suffix")
    parser.add_argument("key_file", type=Path)
    parser.add_argument("model", help="Expected SERVED_MODEL value")
    args = parser.parse_args()
    check(args.url, args.key_file, args.model)
