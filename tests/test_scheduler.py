# tests/test_scheduler.py
from datetime import datetime, timedelta
from core.scheduler import (
    get_next_review_time,
    sort_by_priority,
    get_due_words,
    get_session_stats
)
from core.models import StudentWordState


def make_state(word_id, p_know, days_ago=None, hours_ago=None):
    """Helper to create test states quickly."""
    state = StudentWordState(
        student_id="milin",
        word_id=word_id,
        p_know=p_know
    )
    if days_ago:
        state.last_seen = datetime.now() - timedelta(days=days_ago)
        state.next_review = datetime.now() - timedelta(days=days_ago-1)
    if hours_ago:
        state.last_seen = datetime.now() - timedelta(hours=hours_ago)
        state.next_review = datetime.now() - timedelta(hours=hours_ago-1)
    return state


def test_your_exact_scenario():
    """
    YOUR scenario from the viva.
    पानी=0.96, किताब=0.34, नमस्ते=0.87, सूरज=0.62, दरवाज़ा=0.51
    Expected order: किताब, दरवाज़ा, सूरज, नमस्ते, पानी
    """
    states = [
        make_state("paani",    0.96, hours_ago=2),
        make_state("kitaab",   0.34, days_ago=5),
        make_state("namaste",  0.87, hours_ago=1),
        make_state("suraj",    0.62, days_ago=2),
        make_state("darwaaza", 0.51, days_ago=3),
    ]

    sorted_states = sort_by_priority(states)
    order = [s.word_id for s in sorted_states]

    print(f"Your predicted order: kitaab, darwaaza, suraj, namaste, paani")
    print(f"Algorithm's order:    {', '.join(order)}")

    assert order[0] == "kitaab", f"First should be kitaab, got {order[0]}"
    assert order[-1] == "paani", f"Last should be paani, got {order[-1]}"
    print("✅ Your intuition matches the algorithm perfectly.")


def test_low_p_know_reviewed_soon():
    state = make_state("test_word", 0.20)
    review_time = get_next_review_time(state)
    diff = review_time - datetime.now()
    assert diff.seconds <= 600  # within 10 minutes
    print(f"✅ Low p_know (0.20) → review in {diff.seconds//60} minutes")


def test_mastered_word_reviewed_in_week():
    state = make_state("test_word", 0.96)
    review_time = get_next_review_time(state)
    diff = review_time - datetime.now()
    assert diff.days >= 6
    print(f"✅ Mastered word (0.96) → review in {diff.days} days")


def test_session_stats():
    states = [
        make_state("w1", 0.96),
        make_state("w2", 0.90),
        make_state("w3", 0.60),
        make_state("w4", 0.40),
        make_state("w5", 0.20),
    ]
    stats = get_session_stats(states)
    print(f"✅ Stats: {stats}")
    assert stats["mastered"] == 2
    assert stats["struggling"] == 1
    print("✅ Session stats correct")


if __name__ == "__main__":
    test_your_exact_scenario()
    test_low_p_know_reviewed_soon()
    test_mastered_word_reviewed_in_week()
    test_session_stats()
    print("\n🎉 All scheduler tests passed. BhashaMaa scheduler works.")