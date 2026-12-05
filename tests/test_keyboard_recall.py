# tests/test_keyboard_recall.py
# Recall mode: the browser never supplies (or sees) the answer; the server checks it against the database.
import subprocess
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

import data.database as db
from tests.test_api_auth import make_user

ENGLISH = "door"
HINDI = "दरवाज़ा"


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "test.db")
    db.initialize_database()
    conn = db.get_connection()
    conn.execute("INSERT INTO vocab_cache (id, language, category, original, translation) VALUES (?, ?, ?, ?, ?)",
                 ("w1", "Hindi", "Objects", ENGLISH, HINDI))
    conn.commit()
    conn.close()
    from api.main import app
    return TestClient(app)


def fake_keyboard(monkeypatch, typed):
    seen = {}

    def fake_run(cmd, **kwargs):
        seen["cmd"] = cmd
        return SimpleNamespace(stdout=f"RESULT:{typed}\n", stderr="", returncode=0)

    monkeypatch.setattr(subprocess, "run", fake_run)
    return seen


def start(client, sid, headers, **extra):
    params = {"student_id": sid, "word_id": "w1", **extra}
    return client.post("/cv_keyboard/start", params=params, headers=headers)


def p_know(client, sid, headers):
    return client.get(f"/student/{sid}/stats", headers=headers).json()["words"][0]["p_know"]


def test_keyboard_gets_the_english_prompt(client, monkeypatch):
    sid, h = make_user(client, "asha")
    seen = fake_keyboard(monkeypatch, HINDI)
    assert start(client, sid, h).status_code == 200
    assert ENGLISH in seen["cmd"]          # the window shows "door"


def test_answer_is_checked_against_the_database_not_the_browser(client, monkeypatch):
    sid, h = make_user(client, "asha")
    fake_keyboard(monkeypatch, HINDI)
    # a cheating or buggy browser claims a different target; it must be ignored
    assert start(client, sid, h, target_word="something-else").status_code == 200
    assert p_know(client, sid, h) > 0.2     # counted as CORRECT (0.5)


def test_wrong_typed_answer_counts_as_wrong(client, monkeypatch):
    sid, h = make_user(client, "asha")
    fake_keyboard(monkeypatch, "गलत")
    assert start(client, sid, h).status_code == 200
    assert p_know(client, sid, h) < 0.2     # counted as WRONG (0.08)


def test_unknown_word_is_404(client, monkeypatch):
    sid, h = make_user(client, "asha")
    fake_keyboard(monkeypatch, HINDI)
    r = client.post("/cv_keyboard/start", params={"student_id": sid, "word_id": "nope"}, headers=h)
    assert r.status_code == 404
