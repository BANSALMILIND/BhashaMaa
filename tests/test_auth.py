# tests/test_auth.py
# Tests for api/auth.py. Uses a tiny throwaway app that mounts the same dependency
# the real /student/{student_id}/stats route uses.
import base64
import json
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from api.auth import create_access_token, decode_token, require_same_student

app = FastAPI()


@app.get("/student/{student_id}/stats")
def stats(student_id: str, _current: str = Depends(require_same_student)):
    return {"student_id": student_id}


client = TestClient(app)


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_token_round_trip():
    assert decode_token(create_access_token("student_a")) == "student_a"


def test_own_data_allowed():
    r = client.get("/student/student_a/stats", headers=auth(create_access_token("student_a")))
    assert r.status_code == 200
    assert r.json()["student_id"] == "student_a"


def test_student_a_cannot_read_student_b():
    r = client.get("/student/student_b/stats", headers=auth(create_access_token("student_a")))
    assert r.status_code == 403


def test_no_token_is_401():
    assert client.get("/student/student_a/stats").status_code == 401


def test_garbage_token_is_401():
    assert client.get("/student/student_a/stats", headers=auth("not.a.token")).status_code == 401


def test_expired_token_is_401():
    token = create_access_token("student_a", ttl_minutes=-1)
    r = client.get("/student/student_a/stats", headers=auth(token))
    assert r.status_code == 401
    assert "expired" in r.json()["detail"].lower()


def test_token_signed_with_wrong_secret_is_401():
    token = create_access_token("student_a", secret="attacker-secret-that-is-long-enough-32b")
    assert client.get("/student/student_a/stats", headers=auth(token)).status_code == 401


def test_tampered_signature_is_401():
    header, payload, sig = create_access_token("student_a").split(".")
    flipped = sig[:5] + ("A" if sig[5] != "A" else "B") + sig[6:]
    bad = f"{header}.{payload}.{flipped}"
    assert client.get("/student/student_a/stats", headers=auth(bad)).status_code == 401


def test_forged_payload_with_old_signature_is_401():
    # attacker edits the payload to claim to be student_b but cannot re-sign it
    header, payload, sig = create_access_token("student_a").split(".")
    data = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
    data["sub"] = "student_b"
    forged_payload = base64.urlsafe_b64encode(json.dumps(data).encode()).decode().rstrip("=")
    forged = f"{header}.{forged_payload}.{sig}"
    assert client.get("/student/student_b/stats", headers=auth(forged)).status_code == 401


def test_alg_none_token_is_rejected():
    now = datetime.now(timezone.utc)
    token = jwt.encode({"sub": "student_b", "exp": now + timedelta(minutes=5)}, key=None, algorithm="none")
    assert client.get("/student/student_b/stats", headers=auth(token)).status_code == 401
