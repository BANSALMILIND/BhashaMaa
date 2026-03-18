import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import os
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "bhashamaa.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

conn = get_connection()
cursor = conn.cursor()

# Add auth columns to students table
try:
    cursor.execute("ALTER TABLE students ADD COLUMN email TEXT UNIQUE")
    print("✅ Added email column")
except:
    print("⚠️ email column already exists")

try:
    cursor.execute("ALTER TABLE students ADD COLUMN password_hash TEXT")
    print("✅ Added password_hash column")
except:
    print("⚠️ password_hash column already exists")

try:
    cursor.execute("ALTER TABLE students ADD COLUMN username TEXT")
    print("✅ Added username column")
except:
    print("⚠️ username column already exists")

conn.commit()
conn.close()
print("✅ Database updated for auth!")