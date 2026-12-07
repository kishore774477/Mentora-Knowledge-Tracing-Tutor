"""Wires BKT, the question bank, grading and the selector into a session
API: get the next question, ask for a hint (never the answer), submit an
answer (grades it and updates mastery), or give up and reveal the answer
(which does NOT update mastery -- only a genuine graded attempt does).
"""
from .bkt import DEFAULT_PARAMS, predict_correct_prob, update
from .grading import check_answer
from .learner import Attempt, LearnerState
from .question_bank import QUESTIONS_BY_ID
from .selector import pick_next_question


def next_question(state: LearnerState):
    q = pick_next_question(state.mastery, state.attempts_by_question)
    if q is None:
        state.current_question_id = None
        return None
    state.current_question_id = q.id
    state.hint_level = 0
    return q


def request_hint(state: LearnerState):
    if state.current_question_id is None:
        return None
    q = QUESTIONS_BY_ID[state.current_question_id]
    if state.hint_level >= len(q.hints):
        return None  # hints exhausted -- caller should offer reveal_answer instead
    hint = q.hints[state.hint_level]
    state.hint_level += 1
    return {"hint": hint, "hint_level": state.hint_level, "hints_total": len(q.hints)}


def submit_answer(state: LearnerState, student_answer: str):
    if state.current_question_id is None:
        raise ValueError("no active question")
    q = QUESTIONS_BY_ID[state.current_question_id]
    correct = check_answer(q, student_answer)

    p_before = state.mastery[q.concept]
    predicted_prob_correct = predict_correct_prob(p_before, DEFAULT_PARAMS)
    p_after = update(p_before, correct, DEFAULT_PARAMS)
    state.mastery[q.concept] = p_after

    state.attempts_by_question[q.id] = state.attempts_by_question.get(q.id, 0) + 1
    state.history.append(Attempt(
        concept=q.concept, question_id=q.id, correct=correct,
        p_know_before=p_before, p_know_after=p_after, hints_used=state.hint_level,
    ))
    state.current_question_id = None
    return {
        "correct": correct, "concept": q.concept,
        "p_know_before": round(p_before, 4), "p_know_after": round(p_after, 4),
        "predicted_prob_correct": round(predicted_prob_correct, 4),
        "explanation": q.explanation,
    }


def reveal_answer(state: LearnerState):
    if state.current_question_id is None:
        return None
    q = QUESTIONS_BY_ID[state.current_question_id]
    state.current_question_id = None
    state.hint_level = 0
    return {"answer": q.answer_patterns[0], "explanation": q.explanation}
