# tests/test_keyboard_endpoint.py
# /cv_keyboard/start launches a camera window in a separate process. These tests fake that process.
import subprocess
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import data.database as db
from tests.test_api_auth import make_user

TARGET = "पानी"


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    db.initialize_database()
    conn = db.get_connection()   # the endpoint now looks the word up, so the word must exist
    conn.execute("INSERT INTO vocab_cache (id, language, category, original, translation) VALUES (?, ?, ?, ?, ?)",
                 ("w1", "Hindi", "Objects", "water", TARGET))
    conn.commit()
    conn.close()
    from api.main import app
    return TestClient(app)


def params(student_id):
    return {"student_id": student_id, "word_id": "w1", "target_word": TARGET}


def test_keyboard_requires_token(client):
    sid, _ = make_user(client, "asha")
    assert client.post("/cv_keyboard/start", params=params(sid)).status_code == 401


def test_keyboard_for_someone_else_is_403(client):
    a, ha = make_user(client, "asha")
    b, hb = make_user(client, "ravi")
    assert client.post("/cv_keyboard/start", params=params(b), headers=ha).status_code == 403


def test_crashed_keyboard_is_an_error_not_a_wrong_answer(client, monkeypatch):
    sid, h = make_user(client, "asha")
    crashed = SimpleNamespace(stdout="", stderr="UnicodeEncodeError: 'charmap' codec can't encode", returncode=1)
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: crashed)

    r = client.post("/cv_keyboard/start", params=params(sid), headers=h)

    assert r.status_code == 500
    assert "UnicodeEncodeError" in r.json()["detail"]
    # the student's progress must be untouched
    #assert client.get(f"/student/{sid}/stats", headers=h).json()["total_words"] == 0
    words = client.get(f"/student/{sid}/stats", headers=h).json()["words"]
    assert all(w["times_seen"] == 0 and w["p_know"] == pytest.approx(0.2, abs=1e-3) for w in words)


def test_keyboard_timeout_is_504(client, monkeypatch):
    sid, h = make_user(client, "asha")

    def too_slow(*a, **k):
        raise subprocess.TimeoutExpired(cmd="keyboard", timeout=180)

    monkeypatch.setattr(subprocess, "run", too_slow)
    assert client.post("/cv_keyboard/start", params=params(sid), headers=h).status_code == 504
