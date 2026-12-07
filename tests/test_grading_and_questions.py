from mentora.concepts import CONCEPTS
from mentora.grading import check_answer, normalize
from mentora.question_bank import QUESTIONS, QUESTIONS_BY_CONCEPT


def test_normalize_handles_big_o_variants():
    assert normalize("O(log n)") == normalize("o(logn)") == normalize("O (log n)")


def test_check_answer_accepts_listed_variants():
    q = next(q for q in QUESTIONS if q.id == "binary_search_1")
    assert check_answer(q, "O(log n)") is True
    assert check_answer(q, "o(logn)") is True
    assert check_answer(q, "O(n)") is False


def test_check_answer_rejects_empty_string():
    q = QUESTIONS[0]
    assert check_answer(q, "   ") is False


def test_every_question_has_three_hints_and_never_echoes_the_answer():
    for q in QUESTIONS:
        assert len(q.hints) == 3
        for hint in q.hints:
            for accepted in q.answer_patterns:
                assert normalize(accepted) not in normalize(hint), (
                    f"{q.id}: a hint leaks the answer {accepted!r}"
                )


def test_every_concept_has_at_least_two_questions():
    for c in CONCEPTS:
        assert len(QUESTIONS_BY_CONCEPT.get(c.key, [])) >= 2


def test_every_question_references_a_real_concept():
    concept_keys = {c.key for c in CONCEPTS}
    for q in QUESTIONS:
        assert q.concept in concept_keys
