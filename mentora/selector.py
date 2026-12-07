"""Next-question selection: a prerequisite-gated, mastery-targeted policy.
A concept is a candidate only once its prerequisites are sufficiently
mastered (modeling the real constraint that practicing graphs before you
know recursion and queues isn't useful); among candidates, the
least-mastered, not-yet-mastered one is picked next -- the zone of
proximal development, roughly.
"""
from .concepts import CONCEPTS, CONCEPTS_BY_KEY
from .question_bank import QUESTIONS_BY_CONCEPT

READY_THRESHOLD = 0.6
MASTERED_THRESHOLD = 0.9


def ready_concepts(mastery: dict) -> list:
    return [c for c in CONCEPTS if all(mastery.get(p, 0) >= READY_THRESHOLD for p in c.prereqs)]


def pick_next_concept(mastery: dict) -> str:
    candidates = ready_concepts(mastery)
    not_mastered = [c for c in candidates if mastery.get(c.key, 0) < MASTERED_THRESHOLD]
    pool = not_mastered or candidates
    if not pool:
        return None
    pool = sorted(pool, key=lambda c: (mastery.get(c.key, 0), c.key))
    return pool[0].key


def pick_question_for_concept(concept_key: str, mastery: dict, attempts_by_question: dict):
    questions = QUESTIONS_BY_CONCEPT[concept_key]
    m = mastery.get(concept_key, 0)
    preferred_difficulty = "easy" if m < 0.5 else "medium"
    by_difficulty = [q for q in questions if q.difficulty == preferred_difficulty] or questions
    # Prefer a question not yet attempted this session; otherwise the least-attempted one.
    by_difficulty = sorted(by_difficulty, key=lambda q: attempts_by_question.get(q.id, 0))
    return by_difficulty[0]


def pick_next_question(mastery: dict, attempts_by_question: dict):
    concept_key = pick_next_concept(mastery)
    if concept_key is None:
        return None
    return pick_question_for_concept(concept_key, mastery, attempts_by_question)
