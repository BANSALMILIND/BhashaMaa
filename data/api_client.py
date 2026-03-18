# data/api_client.py
# BhashaMaa - API Client
# Smart translation fetcher
# Hindi → MyMemory
# Tamil, Telugu, Japanese etc → Google Translate

import requests
from deep_translator import GoogleTranslator
from typing import Optional


# Language codes for MyMemory API
LANGUAGE_CODES = {
    "Hindi": "hi",
    "Tamil": "ta",
    "Japanese": "ja",
    "Telugu": "te",
    "Bengali": "bn"
}

# Languages where MyMemory works well
MYMEMORY_LANGUAGES = ["Hindi"]


def fetch_translation_mymemory(word: str, target_language: str) -> Optional[dict]:
    """
    Fetch translation using MyMemory API.
    Free. No API key needed. 10,000 words/day free tier.
    Works well for Hindi.
    """
    lang_code = LANGUAGE_CODES.get(target_language)
    if not lang_code:
        return None

    try:
        url = "https://api.mymemory.translated.net/get"
        params = {
            "q": word,
            "langpair": f"en|{lang_code}"
        }
        response = requests.get(url, params=params, timeout=5)
        data = response.json()

        if data["responseStatus"] == 200:
            translation = data["responseData"]["translatedText"]
            return {
                "original": word,
                "translation": translation,
                "language": target_language
            }
    except Exception as e:
        print(f"⚠️ MyMemory API failed: {e}")
    return None


def fetch_translation_google(word: str, target_language: str) -> Optional[dict]:
    """
    Fetch translation using Google Translate.
    More accurate for Tamil, Telugu, Japanese etc.
    Free via deep-translator library.
    """
    GOOGLE_LANG_CODES = {
        "Hindi": "hi",
        "Tamil": "ta",
        "Telugu": "te",
        "Japanese": "ja",
        "Bengali": "bn"
    }

    lang_code = GOOGLE_LANG_CODES.get(target_language)
    if not lang_code:
        return None

    try:
        translator = GoogleTranslator(source='en', target=lang_code)
        translation = translator.translate(word)
        return {
            "original": word,
            "translation": translation,
            "language": target_language
        }
    except Exception as e:
        print(f"⚠️ Google Translate failed: {e}")
    return None


def fetch_translation(word: str, target_language: str) -> Optional[dict]:
    """
    Smart translation fetcher.
    Picks the best API based on language.

    Hindi     → MyMemory (works well, 10k/day free)
    All else  → Google Translate (more accurate)

    If primary fails → falls back to the other one.
    """
    if target_language in MYMEMORY_LANGUAGES:
        # Try MyMemory first for Hindi
        result = fetch_translation_mymemory(word, target_language)
        if result:
            return result
        # Fallback to Google if MyMemory fails
        print(f"⚠️ MyMemory failed for {word}, trying Google...")
        return fetch_translation_google(word, target_language)
    else:
        # Use Google for everything else
        result = fetch_translation_google(word, target_language)
        if result:
            return result
        # Fallback to MyMemory if Google fails
        print(f"⚠️ Google failed for {word}, trying MyMemory...")
        return fetch_translation_mymemory(word, target_language)


def fetch_similar_words(word: str, n: int = 5) -> list:
    """
    Fetch semantically similar words using Datamuse API.
    Free. No API key. Perfect for generating quiz distractors.

    Remember YOUR idea — wrong options should be semantically
    close to correct answer, not random.
    This makes BhashaMaa's quiz smarter than Duolingo.
    """
    try:
        url = "https://api.datamuse.com/words"
        params = {
            "ml": word,
            "max": n
        }
        response = requests.get(url, params=params, timeout=5)
        words = response.json()
        return [w["word"] for w in words]
    except Exception as e:
        print(f"⚠️ Datamuse API failed: {e}")
    return []