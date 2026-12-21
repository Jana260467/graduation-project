"""Verify the expected Week 2 realm and roles in a Keycloak file export."""
import argparse
import json
import re
from pathlib import Path


def check(data, expected=None):
    if isinstance(data, list):
        if len(data) != 1:
            raise ValueError("Expected exactly one exported realm")
        data = data[0]
    realm = data["realm"]
    if not re.fullmatch(r"[A-Za-z0-9._-]+", realm):
        raise ValueError("Invalid realm name")
    if expected and realm != expected:
        raise ValueError(f"Unexpected realm {realm!r}")
    roles = {role["name"] for role in data["roles"]["realm"]}
    missing = {"examinee", "examiner", "admin"} - roles
    if missing:
        raise ValueError("Missing realm roles: " + ", ".join(sorted(missing)))
    return realm


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    parser.add_argument("expected_realm", nargs="?")
    args = parser.parse_args()
    try:
        with args.export.open(encoding="utf-8") as file:
            print(check(json.load(file), args.expected_realm))
    except (KeyError, TypeError, ValueError) as error:
        parser.exit(1, f"Realm check failed: {error}\n")
