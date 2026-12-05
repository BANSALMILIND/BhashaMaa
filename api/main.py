# api/main.py
# BhashaMaa - FastAPI Backend
# The bridge between frontend and all our Python systems

from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from fastapi import FastAPI, HTTPException
import bcrypt
import re
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

from core.bkt import update_knowledge, is_mastered
from core.scheduler import get_session_words, update_schedule, get_session_stats
from core.models import StudentWordState
from data.database import (
    initialize_database,
    save_student_state,
    log_answer,
    get_connection
)
from data.vocab_loader import load_word, load_category
from api.auth import create_access_token, require_same_student, get_current_student_id, check_same_student

# ─────────────────────────
# App setup
# ─────────────────────────
app = FastAPI(
    title="BhashaMaa API",
    description="Adaptive Indic Language Learning System",
    version="0.1.0"
)

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def startup():
    initialize_database()
    # Load wav2vec2 model once at startup
    print("🔄 Loading wav2vec2 model...")
    from speech.scorer import model, processor
    print("✅ wav2vec2 model loaded.")
    print("✅ BhashaMaa API started.")


# ─────────────────────────
# Request/Response Models
# ─────────────────────────

class AnswerRequest(BaseModel):
    student_id: str
    word_id: str
    correct: bool

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    username: str

class LoginRequest(BaseModel):
    email: str
    password: str

class SessionRequest(BaseModel):
    student_id: str
    language: str
    session_size: int = 10


# ─────────────────────────
# ROUTES
# ─────────────────────────

@app.get("/")
def root():
    return {
        "app": "BhashaMaa",
        "message": "भाषामाँ API is running 🙏",
        "version": "0.1.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy", "time": datetime.now().isoformat()}


@app.post("/session/start")
def start_session(req: SessionRequest, _current: str = Depends(get_current_student_id)):
    """
    User taps "Continue Learning".
    Your flow:
    1. Load all word states for this student
    2. Run scheduler → get due words sorted by priority
    3. Return session to frontend
    """
    check_same_student(req.student_id, _current)
    conn = get_connection()
    cursor = conn.cursor()

    # Load all word states for this student
    cursor.execute("""
        SELECT * FROM student_word_states
        WHERE student_id = ?
    """, (req.student_id,))
    rows = cursor.fetchall()
    conn.close()

    # Convert DB rows to StudentWordState objects
    states = []
    for row in rows:
        state = StudentWordState(
            student_id=row["student_id"],
            word_id=row["word_id"],
            p_know=row["p_know"],
            p_learn=row["p_learn"],
            p_guess=row["p_guess"],
            p_slip=row["p_slip"],
            times_seen=row["times_seen"],
            times_correct=row["times_correct"],
            streak=row["streak"],
            last_seen=datetime.fromisoformat(row["last_seen"]) if row["last_seen"] else None,
            next_review=datetime.fromisoformat(row["next_review"]) if row["next_review"] else None
        )
        states.append(state)

    # Get session words using YOUR scheduler algorithm
    session_words = get_session_words(states, req.session_size)
    stats = get_session_stats(states)

    # Load word details from vocab cache
    session_data = []
    for state in session_words:
        conn2 = get_connection()
        cursor2 = conn2.cursor()
        cursor2.execute("SELECT * FROM vocab_cache WHERE id = ?", (state.word_id,))
        word = cursor2.fetchone()
        conn2.close()

        if word:
            session_data.append({
                "word_id": state.word_id,
                "hindi": word["translation"],
                "english": word["original"],
                "transliteration": word["transliteration"],
                "example": word["example"],
                "p_know": round(state.p_know, 3),
                "times_seen": state.times_seen,
                "is_new": state.times_seen == 0
            })

    return {
        "student_id": req.student_id,
        "session_size": len(session_data),
        "words": session_data,
        "stats": stats
    }


@app.post("/answer")
def submit_answer(req: AnswerRequest, _current: str = Depends(get_current_student_id)):
    """
    Student answers a question.
    YOUR three steps:
    1. BKT updates p_know
    2. Database saves new state + logs answer
    3. Scheduler sets next review time
    """
    check_same_student(req.student_id, _current)
    # Load current state from DB
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM student_word_states
        WHERE student_id = ? AND word_id = ?
    """, (req.student_id, req.word_id))
    row = cursor.fetchone()
    conn.close()

    # If first time seeing this word → create fresh state
    if row is None:
        state = StudentWordState(
            student_id=req.student_id,
            word_id=req.word_id
        )
    else:
        state = StudentWordState(
            student_id=row["student_id"],
            word_id=row["word_id"],
            p_know=row["p_know"],
            p_learn=row["p_learn"],
            p_guess=row["p_guess"],
            p_slip=row["p_slip"],
            times_seen=row["times_seen"],
            times_correct=row["times_correct"],
            streak=row["streak"],
            last_seen=datetime.fromisoformat(row["last_seen"]) if row["last_seen"] else None,
            next_review=datetime.fromisoformat(row["next_review"]) if row["next_review"] else None
        )

    p_know_before = state.p_know

    # Step 1: BKT updates p_know
    state = update_knowledge(state, req.correct)

    # Step 2: Scheduler sets next review time
    state = update_schedule(state)

    # Step 3: Save to database + log answer
    save_student_state(state)
    log_answer(
        req.student_id,
        req.word_id,
        req.correct,
        p_know_before,
        state.p_know
    )

    return {
        "word_id": req.word_id,
        "correct": req.correct,
        "p_know_before": round(p_know_before, 3),
        "p_know_after": round(state.p_know, 3),
        "next_review": state.next_review.isoformat(),
        "mastered": is_mastered(state),
        "streak": state.streak,
        "message": "✅ Correct! Keep going!" if req.correct else "📚 Review scheduled."
    }


@app.get("/student/{student_id}/stats")
def get_student_stats(student_id: str, _current: str = Depends(require_same_student)):
    """
    Dashboard data.
    Returns all word mastery scores for the progress screen.
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT sws.*, vc.original, vc.translation
        FROM student_word_states sws
        LEFT JOIN vocab_cache vc ON sws.word_id = vc.id
        WHERE sws.student_id = ?
        ORDER BY sws.p_know ASC
    """, (student_id,))
    rows = cursor.fetchall()
    conn.close()

    words = []
    for row in rows:
        words.append({
            "word_id": row["word_id"],
            "english": row["original"],
            "hindi": row["translation"],
            "p_know": round(row["p_know"], 3),
            "times_seen": row["times_seen"],
            "times_correct": row["times_correct"],
            "streak": row["streak"],
            "last_seen": row["last_seen"]
        })

    return {
        "student_id": student_id,
        "total_words": len(words),
        "words": words
    }


@app.post("/vocab/load")
def load_vocab(language: str, category: str, words: list[str]):
    """
    Load a batch of words into the cache.
    Called once to populate the database.
    """
    loaded = []
    for word in words:
        result = load_word(word, language, category)
        if result:
            loaded.append(result)

    return {
        "loaded": len(loaded),
        "words": loaded
    }

@app.get("/quiz/{student_id}")
def get_quiz_question(student_id: str, language: str = "Hindi", mode: str = "hindi_to_english", _current: str = Depends(require_same_student)):
    """
    Get one adaptive quiz question.
    - Picks a due word for this student
    - Finds 3 distractors from same category
    - Returns question + 4 shuffled options
    """
    import random

    conn = get_connection()
    cursor = conn.cursor()

    # Get a due word for this student
    cursor.execute("""
        SELECT sws.word_id, sws.p_know, vc.original, vc.translation, vc.category
        FROM student_word_states sws
        JOIN vocab_cache vc ON sws.word_id = vc.id
        WHERE sws.student_id = ?
        AND vc.language = ?
        AND (sws.next_review IS NULL OR sws.next_review <= datetime('now'))
        ORDER BY sws.p_know ASC
        LIMIT 1
    """, (student_id, language))
    question_row = cursor.fetchone()

    if not question_row:
        conn.close()
        return {"error": "No words due for review"}

    word_id = question_row["word_id"]
    correct_english = question_row["original"]
    correct_hindi = question_row["translation"]
    category = question_row["category"]
    p_know = question_row["p_know"]

    # Get 3 distractors from same category
    cursor.execute("""
        SELECT original, translation FROM vocab_cache
        WHERE category = ?
        AND language = ?
        AND id != ?
        ORDER BY RANDOM()
        LIMIT 3
    """, (category, language, word_id))
    distractor_rows = cursor.fetchall()
    conn.close()

    random.shuffle(distractor_rows)

    if mode == "english_to_hindi":
        distractor_options = [row["translation"] for row in distractor_rows]
        options = distractor_options + [correct_hindi]
        random.shuffle(options)
        return {
            "word_id": word_id,
            "hindi": correct_english,
            "correct": correct_hindi,
            "options": options,
            "category": category,
            "p_know": round(p_know, 3)
        }
    else:
        distractors = [row["original"] for row in distractor_rows]
        options = distractors + [correct_english]
        random.shuffle(options)
        return {
            "word_id": word_id,
            "hindi": correct_hindi,
            "correct": correct_english,
            "options": options,
            "category": category,
            "p_know": round(p_know, 3)
        }

@app.post("/auth/register")
def register(req: RegisterRequest):
    """Register a new user."""
    import re
    
    # Validate email
    if not re.match(r"[^@]+@[^@]+\.[^@]+", req.email):
        raise HTTPException(status_code=400, detail="Invalid email")
    
    # Validate password length
    if len(req.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    # Hash password
    password_hash = bcrypt.hashpw(
        req.password.encode('utf-8'),
        bcrypt.gensalt()
    ).decode('utf-8')

    # Create student_id from email
    student_id = req.email.split('@')[0].lower().replace('.', '_')

    conn = get_connection()
    cursor = conn.cursor()

    # Check if email already exists
    cursor.execute("SELECT id FROM students WHERE email = ?", (req.email,))
    if cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create student
    try:
        cursor.execute("""
            INSERT INTO students (id, name, email, password_hash, username)
            VALUES (?, ?, ?, ?, ?)
        """, (student_id, req.name, req.email, password_hash, req.username))

        # Assign all Hindi words to new student
        cursor.execute("SELECT id FROM vocab_cache WHERE language = 'Hindi'")
        words = cursor.fetchall()
        for word in words:
            cursor.execute("""
                INSERT OR IGNORE INTO student_word_states (student_id, word_id)
                VALUES (?, ?)
            """, (student_id, word['id']))

        conn.commit()
        conn.close()

        return {
            "success": True,
            "student_id": student_id,
            "name": req.name,
            "username": req.username,
            "message": f"Welcome to BhashaMaa, {req.name}! 🙏"
        }
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/auth/login")
def login(req: LoginRequest):
    """Login existing user."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students WHERE email = ?", (req.email,))
    student = cursor.fetchone()
    conn.close()

    if not student:
        raise HTTPException(status_code=401, detail="Email not found")

    if not student["password_hash"]:
        raise HTTPException(status_code=401, detail="Account has no password set")

    # Verify password
    if not bcrypt.checkpw(
        req.password.encode('utf-8'),
        student["password_hash"].encode('utf-8')
    ):
        raise HTTPException(status_code=401, detail="Wrong password")

    return {
        "success": True,
        "student_id": student["id"],
        "name": student["name"],
        "username": student["username"],
        "access_token": create_access_token(student["id"]),
        "token_type": "bearer",
        "message": f"Welcome back, {student['name']}! 🙏"
    }

@app.post("/pronunciation/score")
async def score_pronunciation(
    audio: UploadFile = File(...),
    word: str = Form(...),
    language: str = Form(default="Hindi")
):
    """
    Receive audio file from browser.
    Score pronunciation using wav2vec2.
    """
    import tempfile
    import os
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    # Save uploaded audio to temp file
    tmp = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".wav",
        prefix="bhashamaa_upload_"
    )
    content = await audio.read()
    tmp.write(content)
    tmp.close()

    try:
        # Load wav2vec2 model and score
        from speech.scorer import extract_phonemes, compare_phonemes, generate_reference_audio
        import librosa

        # Get correct phonemes from reference audio
        ref_audio = generate_reference_audio(word, language)
        correct_phonemes = extract_phonemes(ref_audio)

        # Get user phonemes from uploaded audio
        user_phonemes = extract_phonemes(tmp.name)

        # Score
        result = compare_phonemes(user_phonemes, correct_phonemes)

        # Cleanup
        os.unlink(tmp.name)
        os.unlink(ref_audio)

        return {
            "score": result["score"],
            "feedback": result["feedback"],
            "errors": result["errors"],
            "correct_phonemes": correct_phonemes,
            "user_phonemes": user_phonemes
        }

    except Exception as e:
        os.unlink(tmp.name)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/pronunciation/play")
async def play_word(word: str, language: str = "Hindi"):
    """Generate and return audio for a word."""
    from gtts import gTTS
    import tempfile
    from fastapi.responses import FileResponse

    lang_codes = {"Hindi": "hi", "Tamil": "ta", "Telugu": "te"}
    lang = lang_codes.get(language, "hi")

    tts = gTTS(text=word, lang=lang, slow=True)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(tmp.name)

    return FileResponse(tmp.name, media_type="audio/mpeg")

@app.post("/cv_keyboard/start")
def start_cv_keyboard(student_id: str, word_id: str, target_word: str = "", _current: str = Depends(require_same_student)):
    """
    Launch CV keyboard for a target word.
    Returns typed result and updates BKT.
    """
    import subprocess
    import sys

    import os
    from pathlib import Path

    # The correct answer comes from our own database, never from the browser.
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT original, translation FROM vocab_cache WHERE id = ?", (word_id,))
    word_row = cursor.fetchone()
    conn.close()
    if word_row is None:
        raise HTTPException(status_code=404, detail="Unknown word")
    english = word_row["original"]
    target_word = word_row["translation"]

    repo_root = Path(__file__).resolve().parent.parent
    try:
        result = subprocess.run(
            [sys.executable, str(repo_root / "cv_keyboard" / "keyboard_api.py"), target_word, english],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=str(repo_root),
            env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"},
            timeout=180,
        )
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=504, detail="Keyboard timed out after 180 seconds")

    typed = None
    for line in result.stdout.split('\n'):
        if line.startswith("RESULT:"):
            typed = line.replace("RESULT:", "").strip()
            break

    if typed is None:
        raise HTTPException(status_code=500, detail="Keyboard failed: " + (result.stderr or "no output")[-400:])

    correct = typed.strip() == target_word.strip()

    # Update BKT
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM student_word_states
        WHERE student_id = ? AND word_id = ?
    """, (student_id, word_id))
    row = cursor.fetchone()
    conn.close()

    if row:
        from core.models import StudentWordState
        from core.bkt import update_knowledge
        from core.scheduler import update_schedule
        state = StudentWordState(
            student_id=row["student_id"],
            word_id=row["word_id"],
            p_know=row["p_know"],
            p_learn=row["p_learn"],
            p_guess=row["p_guess"],
            p_slip=row["p_slip"],
            times_seen=row["times_seen"],
            times_correct=row["times_correct"],
            streak=row["streak"],
            last_seen=None,
            next_review=None
        )
        state = update_knowledge(state, correct)
        state = update_schedule(state)
        from data.database import save_student_state, log_answer
        save_student_state(state)
        log_answer(student_id, word_id, correct, row["p_know"], state.p_know)

    return {
        "typed": typed,
        "target": target_word,
        "correct": correct,
        "message": "✅ Correct!" if correct else f"❌ You typed '{typed}' instead of '{target_word}'"
    }