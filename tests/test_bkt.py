# tests/test_bkt.py
# Run this to verify BKT engine works correctly

from core.bkt import update_knowledge, is_mastered, schedule_next_review
from core.models import StudentWordState


def test_wrong_answers_decrease_p_know():
    state = StudentWordState(student_id="test_student", word_id="hindi_paani")
    initial_p_know = state.p_know

    # Two wrong answers
    state = update_knowledge(state, correct=False)
    state = update_knowledge(state, correct=False)

    assert state.p_know < initial_p_know
    print(f"✅ Wrong answers decrease p_know: {initial_p_know} → {state.p_know}")


def test_correct_answers_increase_p_know():
    state = StudentWordState(student_id="test_student", word_id="hindi_paani")
    initial_p_know = state.p_know

    # Five correct answers
    for _ in range(5):
        state = update_knowledge(state, correct=True)

    assert state.p_know > initial_p_know
    print(f"✅ Correct answers increase p_know: {initial_p_know} → {state.p_know}")


def test_your_scenario_wrong_wrong_correct():
    """
    YOUR scenario from the viva:
    Q1 Wrong, Q2 Wrong, Q3 Correct
    Expected: still low confidence, around 0.17
    """
    state = StudentWordState(student_id="test_student", word_id="hindi_paani")

    state = update_knowledge(state, correct=False)
    print(f"After Q1 Wrong  → p_know: {state.p_know}")

    state = update_knowledge(state, correct=False)
    print(f"After Q2 Wrong  → p_know: {state.p_know}")

    state = update_knowledge(state, correct=True)
    print(f"After Q3 Correct → p_know: {state.p_know}")

    # Should still be low — your gut said 70% doesn't know
    assert state.p_know < 0.40
    print(f"✅ One correct after two wrong = still uncertain. Your gut was right.")


def test_streak_breaks_on_wrong():
    state = StudentWordState(student_id="test_student", word_id="hindi_paani")

    state = update_knowledge(state, correct=True)
    state = update_knowledge(state, correct=True)
    assert state.streak == 2

    state = update_knowledge(state, correct=False)
    assert state.streak == 0
    print(f"✅ Streak resets to 0 on wrong answer")


def test_mastery_requires_multiple_correct():
    """
    YOUR idea: one correct answer doesn't convince us
    """
    state = StudentWordState(student_id="test_student", word_id="hindi_paani")

    # One correct answer shouldn't = mastered
    state = update_knowledge(state, correct=True)
    assert not is_mastered(state)
    print(f"✅ One correct answer is not mastery")


if __name__ == "__main__":
    test_wrong_answers_decrease_p_know()
    test_correct_answers_increase_p_know()
    test_your_scenario_wrong_wrong_correct()
    test_streak_breaks_on_wrong()
    test_mastery_requires_multiple_correct()
    print("\n🎉 All tests passed. BhashaMaa BKT engine works.")

