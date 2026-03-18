# scripts/load_clean_vocab.py
# Bypasses API completely
# Reads from our verified hindi.json directly into database
import sqlite3
import json
import os
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "bhashamaa.db")
JSON_PATH = os.path.join("data", "vocab", "hindi.json")
def load_clean_vocab():
    # Load clean JSON
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    total = 0
    print("🚀 Loading clean Hindi vocab directly from hindi.json...")
    print("=" * 50)
    for category, words in data["categories"].items():
        print(f"\n📚 {category}")
        for word in words:
            english = word["english"]
            hindi = word["hindi"]
            transliteration = word["transliteration"]
            word_id = f"hindi_{english.replace(' ', '_')}"
            cursor.execute("""
                INSERT OR REPLACE INTO vocab_cache
                (id, original, translation, transliteration, language, category)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (word_id, english, hindi, transliteration, "Hindi", category))
            print(f"  ✅ {english} → {hindi} ({transliteration})")
            total += 1
    conn.commit()
    conn.close()
    print("\n" + "=" * 50)
    print(f"✅ Loaded {total} clean words into database.")
    print("🎉 No API garbage. 100% verified Hindi.")
if __name__ == "__main__":
    load_clean_vocab()