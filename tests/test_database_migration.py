# tests/test_database_migration.py
# A brand-new database and an old one must both end up with the login columns.
import sqlite3

import data.database as db


def columns(path):
    conn = sqlite3.connect(path)
    cols = {row[1] for row in conn.execute("PRAGMA table_info(students)")}
    conn.close()
    return cols


def test_fresh_database_has_login_columns(tmp_path, monkeypatch):
    path = tmp_path / "fresh.db"
    monkeypatch.setattr(db, "DB_PATH", path)
    db.initialize_database()
    assert {"email", "password_hash", "username"} <= columns(path)


def test_old_database_is_upgraded_and_keeps_its_data(tmp_path, monkeypatch):
    path = tmp_path / "old.db"
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE students (id TEXT PRIMARY KEY, name TEXT NOT NULL, "
                 "languages_learning TEXT DEFAULT '[]', created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    conn.execute("INSERT INTO students (id, name) VALUES ('s1', 'Asha')")
    conn.commit()
    conn.close()

    monkeypatch.setattr(db, "DB_PATH", path)
    db.initialize_database()

    assert {"email", "password_hash", "username"} <= columns(path)
    conn = sqlite3.connect(path)
    assert conn.execute("SELECT name FROM students WHERE id='s1'").fetchone()[0] == "Asha"
    conn.close()


def test_initialize_twice_is_safe(tmp_path, monkeypatch):
    path = tmp_path / "twice.db"
    monkeypatch.setattr(db, "DB_PATH", path)
    db.initialize_database()
    db.initialize_database()
    assert {"email", "password_hash", "username"} <= columns(path)
