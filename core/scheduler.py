# core/scheduler.py
# BhashaMaa - Spaced Repetition Scheduler
# Decides WHAT to show and WHEN to show it
# Based entirely on YOUR logic from the viva

from datetime import datetime, timedelta
from core.models import StudentWordState


def get_next_review_time(state: StudentWordState) -> datetime:
    """
    Based on p_know, decide when to show this word next.
    Your logic: low p_know = show soon, high p_know = show later.
    """
    now = datetime.now()
    p = state.p_know

    if p < 0.30:
        # Urgent — student really doesn't know this
        # Show again in 10 minutes
        return now + timedelta(minutes=10)

    elif p < 0.50:
        # Shaky knowledge
        # Show in 1 hour
        return now + timedelta(hours=1)

    elif p < 0.70:
        # Getting there but not solid
        # Show tomorrow
        return now + timedelta(days=1)

    elif p < 0.85:
        # Almost mastered
        # Show in 3 days
        return now + timedelta(days=3)

    else:
        # Mastered — your idea: show once a week for revision
        return now + timedelta(weeks=1)


def get_due_words(states: list[StudentWordState]) -> list[StudentWordState]:
    """
    From all words, return only the ones due for review RIGHT NOW.
    A word is due if next_review is in the past or not set yet.
    """
    now = datetime.now()
    due = []

    for state in states:
        # Never seen before → definitely due
        if state.next_review is None:
            due.append(state)
        # Review time has passed → due
        elif state.next_review <= now:
            due.append(state)

    return due


def sort_by_priority(states: list[StudentWordState]) -> list[StudentWordState]:
    """
    YOUR algorithm from the viva — word for word:

    Rule 1: Lower p_know = higher priority
    Rule 2: If p_know is similar = older last_seen wins

    We implement "similar" as within 0.10 of each other.
    """
    def priority_score(state: StudentWordState):
        # Primary sort: p_know ascending (lower = more urgent)
        primary = state.p_know

        # Secondary sort: last_seen ascending (older = more urgent)
        # If never seen, treat as oldest possible
        if state.last_seen is None:
            secondary = 0
        else:
            # Convert to timestamp — smaller = older = more urgent
            secondary = state.last_seen.timestamp()

        return (round(primary, 1), secondary)

    return sorted(states, key=priority_score)


def get_session_words(
    states: list[StudentWordState],
    session_size: int = 10
) -> list[StudentWordState]:
    """
    Build a study session of N words.

    Logic:
    1. Get all due words
    2. Sort by priority (your algorithm)
    3. Return top N

    This is what BhashaMaa shows when user clicks
    "Continue Learning" on the home screen.
    """
    due = get_due_words(states)
    sorted_due = sort_by_priority(due)
    return sorted_due[:session_size]


def update_schedule(state: StudentWordState) -> StudentWordState:
    """
    After a student answers — update when to show next.
    Connects BKT score to review schedule.
    """
    state.next_review = get_next_review_time(state)
    return state


def get_session_stats(states: list[StudentWordState]) -> dict:
    """
    Stats for the home screen dashboard.
    How many mastered, how many due, how many in progress.
    """
    mastered = sum(1 for s in states if s.p_know >= 0.85)
    due_now = len(get_due_words(states))
    in_progress = sum(1 for s in states if 0.30 <= s.p_know < 0.85)
    struggling = sum(1 for s in states if s.p_know < 0.30)

    return {
        "total": len(states),
        "mastered": mastered,
        "due_now": due_now,
        "in_progress": in_progress,
        "struggling": struggling,
        "mastery_percent": round((mastered / len(states) * 100) if states else 0, 1)
    }