# data/database.py
# BhashaMaa - Local SQLite Database
# Stores users, their progress, and cached vocabulary
# So we never lose data and never hit APIs twice

import sqlite3
import json
from datetime import datetime
from pathlib import Path

# Database file lives in data/ folder
DB_PATH = Path(__file__).parent / "bhashamaa.db"


def get_connection():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us access columns by name
    return conn


def initialize_database():
    """Create all tables, then bring older databases up to date."""
    _create_base_tables()
    _migrate_students_table()


def _migrate_students_table():
    """Add the login columns to `students` if they are missing.
    Fixes fresh databases AND older ones. Safe to run any number of times."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(students)")
    existing = {row[1] for row in cursor.fetchall()}
    for column in ("email", "password_hash", "username"):
        if column not in existing:
            cursor.execute(f"ALTER TABLE students ADD COLUMN {column} TEXT")
    try:
        cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_students_email ON students(email)")
    except sqlite3.IntegrityError:
        pass  # an old database already holds duplicate emails; register() still checks for them
    conn.commit()
    conn.close()


def _create_base_tables():
    """
    Create all tables if they don't exist.
    Run this once when BhashaMaa starts.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Table 1: Vocabulary cache
    # Every word we fetch from API gets saved here
    # Next time we need it → load from here, no API call
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vocab_cache (
            id TEXT PRIMARY KEY,
            language TEXT NOT NULL,
            category TEXT NOT NULL,
            original TEXT NOT NULL,
            translation TEXT NOT NULL,
            transliteration TEXT,
            example TEXT,
            audio_url TEXT,
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Table 2: Students
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            languages_learning TEXT DEFAULT '[]',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Table 3: Student knowledge states
    # This is where BKT data lives per student per word
    # Every answer updates a row in this table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_word_states (
            student_id TEXT NOT NULL,
            word_id TEXT NOT NULL,
            p_know REAL DEFAULT 0.20,
            p_learn REAL DEFAULT 0.10,
            p_guess REAL DEFAULT 0.25,
            p_slip REAL DEFAULT 0.10,
            times_seen INTEGER DEFAULT 0,
            times_correct INTEGER DEFAULT 0,
            streak INTEGER DEFAULT 0,
            last_seen TIMESTAMP,
            next_review TIMESTAMP,
            PRIMARY KEY (student_id, word_id)
        )
    """)

    # Table 4: Answer history
    # Every single answer logged forever
    # This is your research paper data
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS answer_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            word_id TEXT NOT NULL,
            correct INTEGER NOT NULL,
            p_know_before REAL,
            p_know_after REAL,
            answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()
    print("✅ BhashaMaa database initialized.")


def save_word_to_cache(word_data: dict):
    """Save a fetched word to local cache."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO vocab_cache
        (id, language, category, original, translation, transliteration, example, audio_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        word_data["id"],
        word_data["language"],
        word_data["category"],
        word_data["original"],
        word_data["translation"],
        word_data.get("transliteration", ""),
        word_data.get("example", ""),
        word_data.get("audio_url", None)
    ))
    conn.commit()
    conn.close()


def get_word_from_cache(word_id: str) -> dict | None:
    """Try to get a word from local cache. Returns None if not found."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vocab_cache WHERE id = ?", (word_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None


def get_words_by_category(language: str, category: str) -> list:
    """Get all cached words for a language + category."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM vocab_cache
        WHERE language = ? AND category = ?
    """, (language, category))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def save_student_state(state) -> None:
    """Save or update a student's knowledge state for a word."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO student_word_states
        (student_id, word_id, p_know, p_learn, p_guess, p_slip,
         times_seen, times_correct, streak, last_seen, next_review)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        state.student_id,
        state.word_id,
        state.p_know,
        state.p_learn,
        state.p_guess,
        state.p_slip,
        state.times_seen,
        state.times_correct,
        state.streak,
        state.last_seen,
        state.next_review
    ))
    conn.commit()
    conn.close()


def log_answer(student_id: str, word_id: str,
               correct: bool, p_know_before: float, p_know_after: float):
    """
    Log every single answer to history.
    This is your research paper data.
    Every answer = one row = evidence for your experiments.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO answer_history
        (student_id, word_id, correct, p_know_before, p_know_after)
        VALUES (?, ?, ?, ?, ?)
    """, (student_id, word_id, int(correct), p_know_before, p_know_after))
    conn.commit()
    conn.close()


if __name__ == "__main__":
    initialize_database()