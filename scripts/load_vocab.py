# scripts/load_vocab.py
# BhashaMaa - Vocabulary Loader Script
# Fetches words from API and loads into database
# Run once to populate vocab_cache with real words

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.vocab_loader import load_word

# ─────────────────────────────────────────
# Hindi vocabulary — YOUR category order
# Alphabets → Numbers → Greetings → 
# Manners → Objects → Family → Colors → Food
# ─────────────────────────────────────────

HINDI_VOCAB = {
    "Greetings": [
        "hello", "goodbye", "thank you", "sorry",
        "good morning", "good night", "welcome", "please",
        "yes", "no"
    ],
    "Numbers": [
        "one", "two", "three", "four", "five",
        "six", "seven", "eight", "nine", "ten"
    ],
    "Family": [
        "mother", "father", "sister", "brother",
        "grandmother", "grandfather", "son", "daughter",
        "friend", "teacher"
    ],
    "Objects": [
        "water", "food", "book", "door", "sun",
        "moon", "house", "school", "road", "tree"
    ],
    "Colors": [
        "red", "blue", "green", "yellow", "white",
        "black", "orange", "purple", "pink", "brown"
    ],
    "Food": [
        "rice", "bread", "milk", "fruit", "vegetable",
        "sugar", "salt", "oil", "tea", "coffee"
    ],
    "Body": [
        "eye", "ear", "nose", "mouth", "hand",
        "foot", "head", "heart", "face", "hair"
    ],
    "Actions": [
        "eat", "drink", "sleep", "walk", "run",
        "read", "write", "speak", "listen", "learn"
    ],
}

def load_all_hindi():
    total = 0
    failed = 0

    print("🚀 Loading Hindi vocabulary into BhashaMaa database...")
    print("=" * 50)

    for category, words in HINDI_VOCAB.items():
        print(f"\n📚 Category: {category}")
        for word in words:
            result = load_word(word, "Hindi", category)
            if result and result.get("translation"):
                print(f"  ✅ {word} → {result['translation']}")
                total += 1
            else:
                print(f"  ❌ Failed: {word}")
                failed += 1

    print("\n" + "=" * 50)
    print(f"✅ Successfully loaded: {total} words")
    print(f"❌ Failed: {failed} words")
    print(f"📦 All saved to vocab_cache in bhashamaa.db")
    print(f"\n🎉 BhashaMaa now has {total} real Hindi words!")

if __name__ == "__main__":
    load_all_hindi()