# data/vocab_loader.py
# BhashaMaa - Smart Vocabulary Loader
# This is the brain of data fetching.
# API first → Cache → JSON fallback
# User never sees a failure.

import json
from pathlib import Path
from data.database import get_word_from_cache, save_word_to_cache, get_words_by_category
from data.api_client import fetch_translation, fetch_similar_words

# Path to fallback JSON files
VOCAB_DIR = Path(__file__).parent / "vocab"


def load_word(word_english: str, language: str, category: str) -> dict | None:
    """
    Smart word loader. Three attempts:
    1. Check local SQLite cache
    2. Fetch from API and cache it
    3. Fall back to JSON

    User never knows which source was used.
    """

    word_id = f"{language.lower()}_{word_english.lower().replace(' ', '_')}"

    # ─────────────────────────
    # ATTEMPT 1: Local cache
    # ─────────────────────────
    cached = get_word_from_cache(word_id)
    if cached:
        print(f"📦 Loaded from cache: {word_english}")
        return cached

    # ─────────────────────────
    # ATTEMPT 2: API
    # ─────────────────────────
    print(f"🌐 Fetching from API: {word_english} in {language}")
    result = fetch_translation(word_english, language)

    if result:
        word_data = {
            "id": word_id,
            "language": language,
            "category": category,
            "original": word_english,
            "translation": result["translation"],
            "transliteration": "",
            "example": "",
            "audio_url": None
        }
        save_word_to_cache(word_data)
        print(f"✅ Fetched and cached: {word_english} → {result['translation']}")
        return word_data

    # ─────────────────────────
    # ATTEMPT 3: JSON fallback
    # ─────────────────────────
    print(f"⚠️ API failed. Using JSON fallback for {language}")
    return load_from_json_fallback(word_english, language)


def load_category(language: str, category: str) -> list:
    """Load all words for a category. Cache first, JSON fallback."""
    cached_words = get_words_by_category(language, category)
    if cached_words:
        return cached_words
    return load_category_from_json(language, category)


def load_from_json_fallback(word_english: str, language: str) -> dict | None:
    """Last resort — load from local JSON file."""
    try:
        json_path = VOCAB_DIR / f"{language.lower()}.json"
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for category in data["categories"]:
            for word in category["words"]:
                if word["original"].lower() == word_english.lower():
                    return word
    except Exception as e:
        print(f"❌ JSON fallback also failed: {e}")
    return None


def load_category_from_json(language: str, category: str) -> list:
    """Load entire category from JSON fallback."""
    try:
        json_path = VOCAB_DIR / f"{language.lower()}.json"
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for cat in data["categories"]:
            if cat["name"].lower() == category.lower():
                return cat["words"]
    except Exception as e:
        print(f"❌ JSON fallback failed: {e}")
    return []