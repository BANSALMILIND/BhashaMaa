# tests/test_api_auth.py
# Tests the REAL API (api/main.py) against a throwaway SQLite database.
# Proves: no token -> 401, someone else's id -> 403, and a blocked attacker changes nothing.
import pytest
from fastapi.testclient import TestClient

import data.database as db

PASSWORD = "secret123"


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")  # never touch the real database
    db.initialize_database()
    from api.main import app
    return TestClient(app)


def make_user(client, name):
    email = f"{name}@example.com"
    r = client.post("/auth/register", json={"name": name, "email": email, "password": PASSWORD, "username": name})
    assert r.status_code == 200, r.text
    r = client.post("/auth/login", json={"email": email, "password": PASSWORD})
    assert r.status_code == 200, r.text
    body = r.json()
    return body["student_id"], {"Authorization": f"Bearer {body['access_token']}"}


# ---------- login ----------
def test_login_returns_a_token(client):
    sid, headers = make_user(client, "asha")
    assert headers["Authorization"].startswith("Bearer ") and len(headers["Authorization"]) > 40


def test_wrong_password_is_401(client):
    make_user(client, "asha")
    r = client.post("/auth/login", json={"email": "asha@example.com", "password": "nope-nope"})
    assert r.status_code == 401


# ---------- GET /student/{id}/stats ----------
def test_stats_requires_token(client):
    sid, _ = make_user(client, "asha")
    assert client.get(f"/student/{sid}/stats").status_code == 401


def test_stats_own_data_ok(client):
    sid, h = make_user(client, "asha")
    assert client.get(f"/student/{sid}/stats", headers=h).status_code == 200


def test_stats_other_students_data_is_403(client):
    a, ha = make_user(client, "asha")
    b, hb = make_user(client, "ravi")
    assert client.get(f"/student/{b}/stats", headers=ha).status_code == 403


# ---------- GET /quiz/{id} ----------
def test_quiz_requires_token(client):
    sid, _ = make_user(client, "asha")
    assert client.get(f"/quiz/{sid}").status_code == 401


def test_quiz_other_student_is_403(client):
    a, ha = make_user(client, "asha")
    b, hb = make_user(client, "ravi")
    assert client.get(f"/quiz/{b}", headers=ha).status_code == 403


def test_quiz_own_is_not_blocked_by_auth(client):
    sid, h = make_user(client, "asha")
    assert client.get(f"/quiz/{sid}", headers=h).status_code not in (401, 403)


# ---------- POST /session/start ----------
def test_session_requires_token(client):
    sid, _ = make_user(client, "asha")
    assert client.post("/session/start", json={"student_id": sid, "language": "hindi", "session_size": 5}).status_code == 401


def test_session_for_someone_else_is_403(client):
    a, ha = make_user(client, "asha")
    b, hb = make_user(client, "ravi")
    assert client.post("/session/start", json={"student_id": b, "language": "hindi", "session_size": 5}, headers=ha).status_code == 403


def test_session_own_ok(client):
    sid, h = make_user(client, "asha")
    assert client.post("/session/start", json={"student_id": sid, "language": "hindi", "session_size": 5}, headers=h).status_code == 200


# ---------- POST /answer ----------
def test_answer_requires_token(client):
    sid, _ = make_user(client, "asha")
    r = client.post("/answer", json={"student_id": sid, "word_id": "w1", "correct": True})
    assert r.status_code == 401


def test_answer_as_someone_else_is_403(client):
    a, ha = make_user(client, "asha")
    b, hb = make_user(client, "ravi")
    r = client.post("/answer", json={"student_id": b, "word_id": "w1", "correct": True}, headers=ha)
    assert r.status_code == 403


def test_blocked_attacker_does_not_change_victims_progress(client):
    attacker, ha = make_user(client, "mallory")
    victim, hv = make_user(client, "ravi")
    for _ in range(3):
        client.post("/answer", json={"student_id": victim, "word_id": "w1", "correct": False}, headers=ha)
    stats = client.get(f"/student/{victim}/stats", headers=hv).json()
    assert stats["total_words"] == 0


def test_answer_updates_bkt_through_the_api(client):
    # default state p_know=0.20 -> one correct answer -> 0.5 (hand-computed in test_bkt_extra.py)
    sid, h = make_user(client, "asha")
    r = client.post("/answer", json={"student_id": sid, "word_id": "w1", "correct": True}, headers=h)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["p_know_before"] == pytest.approx(0.2, abs=1e-3)
    assert body["p_know_after"] == pytest.approx(0.5, abs=1e-3)
    stats = client.get(f"/student/{sid}/stats", headers=h).json()
    assert stats["total_words"] == 1
