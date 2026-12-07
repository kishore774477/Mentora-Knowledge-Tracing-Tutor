from mentora.bkt import DEFAULT_PARAMS
from mentora.concepts import CONCEPTS
from mentora.engine import next_question, request_hint, reveal_answer, submit_answer
from mentora.learner import new_learner
from mentora.selector import pick_next_concept, ready_concepts


def test_ready_concepts_excludes_those_with_unmet_prereqs():
    mastery = {c.key: DEFAULT_PARAMS.p_init for c in CONCEPTS}
    ready = {c.key for c in ready_concepts(mastery)}
    assert "arrays" in ready and "recursion" in ready
    assert "graphs" not in ready  # needs trees + stacks_queues first


def test_graphs_becomes_ready_once_prereqs_mastered():
    mastery = {c.key: DEFAULT_PARAMS.p_init for c in CONCEPTS}
    mastery["trees"] = 0.95
    mastery["stacks_queues"] = 0.95
    ready = {c.key for c in ready_concepts(mastery)}
    assert "graphs" in ready


def test_pick_next_concept_prefers_lowest_mastery_among_ready():
    mastery = {c.key: 0.5 for c in CONCEPTS}
    mastery["arrays"] = 0.1
    assert pick_next_concept(mastery) == "arrays"


def test_engine_next_question_sets_current_question():
    state = new_learner()
    q = next_question(state)
    assert q is not None
    assert state.current_question_id == q.id
    assert state.hint_level == 0


def test_engine_hint_ladder_never_exceeds_three_and_then_returns_none():
    state = new_learner()
    next_question(state)
    h1 = request_hint(state)
    h2 = request_hint(state)
    h3 = request_hint(state)
    h4 = request_hint(state)
    assert h1["hint_level"] == 1 and h2["hint_level"] == 2 and h3["hint_level"] == 3
    assert h4 is None


def test_engine_submit_correct_answer_updates_mastery_up():
    state = new_learner()
    q = next_question(state)
    from mentora.question_bank import QUESTIONS_BY_ID
    correct_answer = QUESTIONS_BY_ID[q.id].answer_patterns[0]
    result = submit_answer(state, correct_answer)
    assert result["correct"] is True
    assert result["p_know_after"] > result["p_know_before"]
    assert state.current_question_id is None


def test_engine_submit_wrong_answer_does_not_crash_and_clears_question():
    state = new_learner()
    next_question(state)
    result = submit_answer(state, "definitely wrong answer")
    assert result["correct"] is False
    assert state.current_question_id is None


def test_reveal_answer_does_not_update_mastery():
    state = new_learner()
    q = next_question(state)
    mastery_before = dict(state.mastery)
    result = reveal_answer(state)
    assert result is not None
    assert state.mastery == mastery_before
    assert state.current_question_id is None
