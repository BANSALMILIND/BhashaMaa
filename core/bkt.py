# core/bkt.py
# BhashaMaa - Bayesian Knowledge Tracing Engine
# This is the brain. Every time a student answers,
# this file updates what we know about them.

from core.models import StudentWordState
from datetime import datetime, timedelta


def update_knowledge(state: StudentWordState, correct: bool) -> StudentWordState:
    """
    Takes current knowledge state + whether student got it right.
    Returns updated knowledge state.
    
    This runs every single time a student answers a question.
    """

    p_k = state.p_know      # current belief: do they know it?
    p_g = state.p_guess     # chance of lucky guess
    p_s = state.p_slip      # chance of unlucky mistake
    p_l = state.p_learn     # chance of learning from this attempt

    # ─────────────────────────────────────────────
    # STEP 1: What's the probability of this answer?
    # ─────────────────────────────────────────────
    # Two ways to get it RIGHT:
    #   - They knew it AND didn't slip
    #   - They didn't know it BUT guessed
    #
    # Two ways to get it WRONG:
    #   - They knew it BUT slipped
    #   - They didn't know it AND didn't guess

    if correct:
        p_answer = (p_k * (1 - p_s)) + ((1 - p_k) * p_g)
    else:
        p_answer = (p_k * p_s) + ((1 - p_k) * (1 - p_g))

    # ─────────────────────────────────────────────
    # STEP 2: Update belief using Bayes theorem
    # ─────────────────────────────────────────────
    # Given what they just answered, how likely is it they knew it?

    if correct:
        p_know_given_answer = (p_k * (1 - p_s)) / p_answer
    else:
        p_know_given_answer = (p_k * p_s) / p_answer

    # ─────────────────────────────────────────────
    # STEP 3: Account for learning
    # ─────────────────────────────────────────────
    # Even if they didn't know it before this attempt,
    # they might have learned from doing the question.
    # This is why we add the learning term AFTER updating.

    p_know_new = p_know_given_answer + ((1 - p_know_given_answer) * p_l)

    # ─────────────────────────────────────────────
    # STEP 4: Update the state object
    # ─────────────────────────────────────────────
    state.p_know = min(0.99, round(p_know_new, 4))
    state.times_seen += 1
    state.last_seen = datetime.now()

    if correct:
        state.times_correct += 1
        state.streak += 1
    else:
        state.streak = 0      # streak breaks on wrong answer

    return state


def is_mastered(state: StudentWordState, threshold: float = 0.85) -> bool:
    """
    Has the student mastered this word?
    
    We say YES only if:
    - p_know is above threshold (default 85%)
    - They've seen it at least 3 times (not just lucky once)
    - Current streak is at least 2
    
    This is YOUR idea from the viva —
    one correct answer doesn't convince us.
    """
    return (
        state.p_know >= threshold and
        state.times_seen >= 3 and
        state.streak >= 2
    )


def schedule_next_review(state: StudentWordState) -> datetime:
    """
    When should we show this word again?
    
    This is YOUR logic from this morning:
    - Got it wrong → show again very soon
    - Got it right few times → show tomorrow
    - Mastered → show in a week
    
    This is spaced repetition.
    """
    now = datetime.now()

    if state.p_know < 0.30:
        # They really don't know it → show again in 10 minutes
        return now + timedelta(minutes=10)

    elif state.p_know < 0.50:
        # Shaky knowledge → show again in 1 hour
        return now + timedelta(hours=1)

    elif state.p_know < 0.70:
        # Getting there → show tomorrow
        return now + timedelta(days=1)

    elif state.p_know < 0.85:
        # Almost mastered → show in 3 days
        return now + timedelta(days=3)

    else:
        # Mastered → show in a week
        return now + timedelta(weeks=1)


def get_weak_words(states: list[StudentWordState], top_n: int = 5) -> list[StudentWordState]:
    """
    YOUR idea from this morning:
    "Remember what I got wrong yesterday and ask me that"
    
    Returns the N words the student knows least well.
    These are what BhashaMaa prioritizes showing next.
    """
    # Sort by p_know ascending = weakest words first
    sorted_states = sorted(states, key=lambda s: s.p_know)
    return sorted_states[:top_n]