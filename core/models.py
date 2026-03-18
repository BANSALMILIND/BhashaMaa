# core/models.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class Concept:
    id: str
    language: str
    category: str
    name: str

@dataclass  
class Word:
    id: str
    concept_id: str
    original: str
    translation: str
    transliteration: str
    audio_url: Optional[str] = None

@dataclass
class StudentWordState:
    student_id: str
    word_id: str
    p_know: float = 0.20
    p_learn: float = 0.05  # was 0.10
    p_guess: float = 0.25
    p_slip: float = 0.10
    times_seen: int = 0
    times_correct: int = 0
    last_seen: Optional[datetime] = None
    next_review: Optional[datetime] = None
    streak: int = 0

@dataclass
class Student:
    id: str
    name: str
    languages_learning: list = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)