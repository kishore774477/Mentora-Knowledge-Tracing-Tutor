"""A learner's live state: per-concept mastery (the BKT P(know) estimate),
the current question and how many hints have been used on it, and a
history of attempts. One shared BKT parameter set is used across concepts
for simplicity -- see README Limitations on per-skill calibration.
"""
from dataclasses import dataclass, field

from .bkt import DEFAULT_PARAMS
from .concepts import CONCEPTS


@dataclass
class Attempt:
    concept: str
    question_id: str
    correct: bool
    p_know_before: float
    p_know_after: float
    hints_used: int


@dataclass
class LearnerState:
    mastery: dict = field(default_factory=dict)
    current_question_id: str = None
    hint_level: int = 0
    history: list = field(default_factory=list)
    attempts_by_question: dict = field(default_factory=dict)


def new_learner() -> LearnerState:
    return LearnerState(mastery={c.key: DEFAULT_PARAMS.p_init for c in CONCEPTS})
