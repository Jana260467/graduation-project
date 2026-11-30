import base64
import json

import pytest

livekit = pytest.importorskip("livekit.api")

from livekit_check import main, make_token  # noqa: E402


def test_token_has_room_grant():
    tok = make_token("devkey", "secret", "exam-x")
    payload = json.loads(base64.urlsafe_b64decode(tok.split(".")[1] + "=="))
    assert payload["sub"] == "examiner-agent"
    assert payload["video"]["room"] == "exam-x" and payload["video"]["roomJoin"] is True


def test_reports_failure_when_server_down(capsys):
    assert main(["--url", "http://127.0.0.1:9"]) == 1
    assert "FAILED" in capsys.readouterr().out
