# speech/scorer.py
# BhashaMaa - Pronunciation Scorer
# Records user speech → compares to correct pronunciation
# Gives phoneme-level feedback
#
# Pipeline YOU designed:
# gTTS reference → record user → clean audio → 
# extract phonemes → compare → score → feedback

import os
import tempfile
import json
import difflib
import speech_recognition as sr
from gtts import gTTS
from transformers import Wav2Vec2Processor, Wav2Vec2ForCTC
from pathlib import Path
import torch

# ─────────────────────────────────────────
# Supported languages for pronunciation
# ─────────────────────────────────────────
SPEECH_LANG_CODES = {
    "Hindi":    "hi",
    "Tamil":    "ta",
    "Telugu":   "te",
    "Japanese": "ja"
}

# ─────────────────────────────────────────
# Model loading — local first, HF fallback
# Download once → saved forever on your machine
# ─────────────────────────────────────────
MODEL_CACHE = Path("models/hindi_wav2vec2")
HF_MODEL = "Harveenchadha/vakyansh-wav2vec2-hindi-him-4200"

print("🔄 Loading wav2vec2 Hindi model...")

if MODEL_CACHE.exists():
    # Local copy exists — load instantly, no internet needed
    print("📦 Loading from local model cache...")
    processor = Wav2Vec2Processor.from_pretrained(str(MODEL_CACHE))
    model = Wav2Vec2ForCTC.from_pretrained(str(MODEL_CACHE))
else:
    # First time — download from HuggingFace
    print("🌐 Downloading model first time (~380MB)...")
    processor = Wav2Vec2Processor.from_pretrained(HF_MODEL)
    model = Wav2Vec2ForCTC.from_pretrained(HF_MODEL)

    # Save locally so we never need internet again
    MODEL_CACHE.mkdir(parents=True, exist_ok=True)
    processor.save_pretrained(str(MODEL_CACHE))
    model.save_pretrained(str(MODEL_CACHE))
    print(f"✅ Model saved locally at {MODEL_CACHE}")

print("✅ wav2vec2 model loaded.")


# ─────────────────────────────────────────
# STEP 1: Generate reference audio using gTTS
# YOUR idea: use gTTS for correct pronunciation
# ─────────────────────────────────────────

def generate_reference_audio(word: str, language: str) -> str:
    """
    Generate correct pronunciation audio using gTTS.
    Returns path to temporary audio file.
    """
    lang_code = SPEECH_LANG_CODES.get(language, "hi")
    tts = gTTS(text=word, lang=lang_code, slow=True)

    tmp = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".mp3",
        prefix="bhashamaa_ref_"
    )
    tts.save(tmp.name)
    return tmp.name


# ─────────────────────────────────────────
# STEP 2: Record user audio
# YOUR idea: clean noise before recording
# ─────────────────────────────────────────

def record_user_audio(duration: int = 4) -> str:
    """
    Record user speaking into microphone.
    Returns path to recorded audio file.
    """
    recognizer = sr.Recognizer()

    print(f"\n🎤 Speak now! Recording for {duration} seconds...")
    print(f"   Say the word clearly into your microphone.")

    with sr.Microphone() as source:
        # Clean background noise first — YOUR idea
        recognizer.adjust_for_ambient_noise(source, duration=0.5)

        try:
            audio = recognizer.listen(
                source,
                timeout=duration,
                phrase_time_limit=duration
            )
            print("✅ Recording complete.")

            tmp = tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".wav",
                prefix="bhashamaa_user_"
            )
            with open(tmp.name, "wb") as f:
                f.write(audio.get_wav_data())

            return tmp.name

        except sr.WaitTimeoutError:
            print("⚠️ No speech detected. Please try again.")
            return None


# ─────────────────────────────────────────
# STEP 3: Extract phonemes using wav2vec2
# Core ML component — Hindi fine-tuned model
# ─────────────────────────────────────────

def extract_phonemes(audio_path: str) -> str:
    """
    Uses Hindi fine-tuned wav2vec2 to extract
    what sounds were made from audio file.
    Returns clean Hindi characters detected.
    """
    try:
        import librosa

        # Load and resample to 16kHz — wav2vec2 requires this
        speech, rate = librosa.load(audio_path, sr=16000)

        # Process through wav2vec2
        inputs = processor(
            speech,
            sampling_rate=16000,
            return_tensors="pt",
            padding=True
        )

        with torch.no_grad():
            logits = model(**inputs).logits

        # Get most likely prediction
        predicted_ids = torch.argmax(logits, dim=-1)
        transcription = processor.decode(predicted_ids[0])

        # Clean separator tokens
        clean = transcription.replace("<s>", "").replace("</s>", "").strip()
        return clean

    except Exception as e:
        print(f"⚠️ Phoneme extraction failed: {e}")
        return ""


# ─────────────────────────────────────────
# STEP 4: Compare + Score
# YOUR formula: correct_matches/total × 100
# ─────────────────────────────────────────

def compare_phonemes(user_text: str, correct_text: str) -> dict:
    """
    YOUR scoring formula from the viva:
    correct_phonemes / total_phonemes × 100

    Uses difflib sequence matching —
    same concept as Git diff but for sounds.
    """
    # Remove spaces before comparing — spaces are not sounds
    user_chars = list(user_text.replace(" ", "").strip())
    correct_chars = list(correct_text.replace(" ", "").strip())

    if not correct_chars:
        return {
            "score": 0,
            "feedback": "❌ Could not generate reference audio.",
            "errors": []
        }

    # SequenceMatcher finds matching blocks
    matcher = difflib.SequenceMatcher(
        None,
        correct_chars,
        user_chars
    )

    # Count matching sounds
    matching = sum(
        block.size
        for block in matcher.get_matching_blocks()
    )

    # YOUR formula from viva
    total = max(len(correct_chars), len(user_chars))
    score = round((matching / total) * 100, 1)

    # Find specific mismatches
    errors = []
    for opcode, i1, i2, j1, j2 in matcher.get_opcodes():
        if opcode == 'replace':
            correct_sound = ''.join(correct_chars[i1:i2])
            user_sound = ''.join(user_chars[j1:j2])
            errors.append(
                f"Expected '{correct_sound}' but heard '{user_sound}'"
            )
        elif opcode == 'delete':
            missing = ''.join(correct_chars[i1:i2])
            errors.append(f"Missing sound '{missing}'")
        elif opcode == 'insert':
            extra = ''.join(user_chars[j1:j2])
            errors.append(f"Extra sound '{extra}'")

    # Feedback levels — YOUR design from viva
    if score >= 95:
        feedback = "🎉 Perfect pronunciation!"
    elif score >= 80:
        feedback = f"✅ Good! Minor errors: {'; '.join(errors[:2])}"
    elif score >= 60:
        feedback = f"⚠️ Getting there. Errors: {'; '.join(errors[:3])}"
    else:
        feedback = f"❌ Needs practice. Issues: {'; '.join(errors[:3])}"

    return {
        "score": score,
        "feedback": feedback,
        "errors": errors,
        "user_said": user_text,
        "correct": correct_text,
        "matching_sounds": matching,
        "total_sounds": total
    }


# ─────────────────────────────────────────
# MAIN: Complete pronunciation scoring
# YOUR pipeline end to end
# ─────────────────────────────────────────

def score_pronunciation(word: str, language: str) -> dict:
    """
    Complete pipeline YOU designed:
    1. Generate reference audio (gTTS)
    2. Extract correct phonemes (wav2vec2)
    3. Record user audio (mic)
    4. Extract user phonemes (wav2vec2)
    5. Compare + score (your formula)
    6. Return detailed feedback
    """
    print(f"\n🎯 Pronunciation test: '{word}' in {language}")

    # Step 1: Generate reference audio
    print("📢 Generating correct pronunciation...")
    ref_audio = generate_reference_audio(word, language)

    # Step 2: Extract correct phonemes
    print("🔍 Analyzing correct pronunciation...")
    correct_phonemes = extract_phonemes(ref_audio)
    print(f"   Reference: {correct_phonemes}")

    # Step 3 + 4: Record and extract user phonemes
    user_audio = record_user_audio(duration=4)
    if not user_audio:
        return {
            "score": 0,
            "feedback": "❌ No speech detected. Please try again.",
            "errors": []
        }

    print("🔍 Analyzing your pronunciation...")
    user_phonemes = extract_phonemes(user_audio)
    print(f"   You said: {user_phonemes}")

    # Step 5: Compare + score
    result = compare_phonemes(user_phonemes, correct_phonemes)

    # Cleanup temp files
    try:
        os.unlink(ref_audio)
        os.unlink(user_audio)
    except:
        pass

    print(f"\n📊 Score: {result['score']}%")
    print(f"💬 {result['feedback']}")

    return result


# ─────────────────────────────────────────
# Test
# ─────────────────────────────────────────

if __name__ == "__main__":
    result = score_pronunciation("नमस्ते", "Hindi")
    print("\nFull result:")
    print(json.dumps(result, indent=2, ensure_ascii=False))