# patch_db.py - fixes the missing students columns (email, password_hash, username).
# Run from the repo root:  python patch_db.py
# Safe: stops unless the target is found exactly once. Backup: data/database.py.orig
import shutil
import sys

PATH = "data/database.py"

with open(PATH, "r", encoding="utf-8", newline="") as f:
    src = f.read()

nl = "\r\n" if "\r\n" in src else "\n"

if "_migrate_students_table" in src:
    sys.exit("Already patched. Nothing to do.")

old = "def initialize_database():"
n = src.count(old)
if n != 1:
    sys.exit(f"STOP: expected exactly 1 match for {old!r}, found {n}. No changes made.")

new = '''def initialize_database():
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


def _create_base_tables():'''.replace("\n", nl)

shutil.copyfile(PATH, PATH + ".orig")
src = src.replace(old, new)

with open(PATH, "w", encoding="utf-8", newline="") as f:
    f.write(src)
print("Patched data/database.py (backup: data/database.py.orig). Now run: python -m pytest -q")
