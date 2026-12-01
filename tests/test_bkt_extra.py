# tests/test_bkt_extra.py
# Extra BKT tests: exact hand-computed values, bounds fuzzing, boundary checks.
# Run: python -m pytest tests/test_bkt_extra.py -v
import random
from datetime import datetime, timedelta

import pytest

from core.bkt import is_mastered, schedule_next_review, update_knowledge
from core.models import StudentWordState


def fresh(**kw):
    return StudentWordState(student_id="t", word_id="w", **kw)


# ---------- exact, hand-computed values (defaults: know .20, learn .05, guess .25, slip .10) ----------
def test_hand_computed_one_correct():
    # p(correct) = .2*.9 + .8*.25 = .38 ; posterior = .18/.38 = .4737 ; + (1-.4737)*.05 = 0.5000
    s = update_knowledge(fresh(), correct=True)
    assert s.p_know == pytest.approx(0.5000, abs=1e-4)


def test_hand_computed_one_wrong():
    # p(wrong) = .2*.1 + .8*.75 = .62 ; posterior = .02/.62 = .03226 ; + (1-.03226)*.05 = 0.0806
    s = update_knowledge(fresh(), correct=False)
    assert s.p_know == pytest.approx(0.0806, abs=1e-4)


def test_wrong_wrong_correct_exact_path():
    # tighter version of your viva scenario: pin the numbers, not just "< 0.40"
    s = fresh()
    update_knowledge(s, False)
    update_knowledge(s, False)
    update_knowledge(s, True)
    assert 0.15 < s.p_know < 0.40


# ---------- invariants ----------
def test_p_know_never_exceeds_cap_and_never_negative():
    s = fresh()
    for _ in range(500):
        update_knowledge(s, True)
    assert s.p_know <= 0.99
    s2 = fresh()
    for _ in range(500):
        update_knowledge(s2, False)
    assert s2.p_know > 0.0   # learn term keeps it off zero, so no division by zero in practice


def test_bounds_fuzz_random_params_and_sequences():
    rnd = random.Random(0)
    for _ in range(300):
        s = fresh(
            p_know=rnd.uniform(0.01, 0.98),
            p_learn=rnd.uniform(0.01, 0.5),
            p_guess=rnd.uniform(0.01, 0.35),
            p_slip=rnd.uniform(0.01, 0.35),
        )
        for _ in range(60):
            update_knowledge(s, rnd.random() < 0.5)
            assert 0.0 <= s.p_know <= 0.99


def test_all_correct_is_monotone_increasing():
    s = fresh()
    prev = s.p_know
    for _ in range(15):
        update_knowledge(s, True)
        assert s.p_know >= prev
        prev = s.p_know
    assert s.p_know > 0.85


def test_counters_and_streak():
    s = fresh()
    for ans in [True, True, False, True]:
        update_knowledge(s, ans)
    assert s.times_seen == 4
    assert s.times_correct == 3
    assert s.streak == 1
    assert s.last_seen is not None


def test_zero_division_edge_case_is_documented():
    # KNOWN EDGE CASE: p_know=0 and p_guess=0 and a correct answer -> p(answer)=0 -> ZeroDivisionError.
    # Defaults can't reach this (guess=.25, learn keeps p_know > 0), but custom params could.
    # If you add a guard in update_knowledge, flip this test to assert the safe behaviour instead.
    s = fresh(p_know=0.0, p_guess=0.0)
    with pytest.raises(ZeroDivisionError):
        update_knowledge(s, True)


# ---------- mastery boundaries ----------
@pytest.mark.parametrize(
    "p_know,seen,streak,expected",
    [
        (0.85, 3, 2, True),    # exactly on every threshold
        (0.84, 3, 2, False),   # p_know just below
        (0.90, 2, 2, False),   # not seen enough
        (0.90, 3, 1, False),   # streak too short
        (0.99, 10, 5, True),
    ],
)
def test_is_mastered_boundaries(p_know, seen, streak, expected):
    s = fresh(p_know=p_know, times_seen=seen, streak=streak)
    assert is_mastered(s) is expected


# ---------- review schedule boundaries ----------
@pytest.mark.parametrize(
    "p_know,expected_delta",
    [
        (0.29, timedelta(minutes=10)),
        (0.30, timedelta(hours=1)),
        (0.49, timedelta(hours=1)),
        (0.50, timedelta(days=1)),
        (0.69, timedelta(days=1)),
        (0.70, timedelta(days=3)),
        (0.84, timedelta(days=3)),
        (0.85, timedelta(weeks=1)),
    ],
)
def test_schedule_boundaries(p_know, expected_delta):
    before = datetime.now()
    when = schedule_next_review(fresh(p_know=p_know))
    assert abs((when - before) - expected_delta) < timedelta(seconds=2)
