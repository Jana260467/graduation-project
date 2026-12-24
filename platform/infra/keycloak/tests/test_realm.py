"""The Week 2 realm: three roles, one test user per role, no secrets (checked with Student 3's check-realm.py)."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REALM = json.loads((HERE / "realm-ai-examiner.json").read_text(encoding="utf-8"))


def load_check_realm():
    spec = importlib.util.spec_from_file_location("check_realm", HERE.parent / "backup" / "check-realm.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_passes_student3_realm_check():
    assert load_check_realm().check(REALM, "ai-examiner") == "ai-examiner"


def test_one_test_user_per_role():
    group_role = {"/" + g["name"]: g["realmRoles"] for g in REALM["groups"]}
    roles = sorted(r for u in REALM["users"] for g in u["groups"] for r in group_role[g])
    assert roles == ["admin", "examinee", "examiner"]


def test_no_secrets_in_the_file():
    text = json.dumps(REALM).lower()
    for word in ("credentials", "\"secret\"", "\"password\"", "\"value\""):
        assert word not in text
    assert all(c["publicClient"] for c in REALM["clients"])
