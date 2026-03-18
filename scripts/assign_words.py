import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.database import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("INSERT OR IGNORE INTO students (id, name) VALUES ('milin', 'Milind')")

cursor.execute("SELECT id FROM vocab_cache WHERE language = 'Hindi'")
words = cursor.fetchall()

for word in words:
    cursor.execute("""
        INSERT OR IGNORE INTO student_word_states (student_id, word_id)
        VALUES ('milin', ?)
    """, (word['id'],))

conn.commit()
conn.close()
print(f'Done! Assigned {len(words)} words to milin.')