"""Bayesian Knowledge Tracing (Corbett & Anderson, 1995) -- the standard
4-parameter HMM used to track per-skill mastery from a sequence of
right/wrong observations.

Parameters, all per skill:
  p_init     -- P(L0): probability the skill is already known before practice
  p_transit  -- P(T): probability of learning the skill on each opportunity, if not already known
  p_slip     -- P(S): probability of a wrong answer despite knowing the skill
  p_guess    -- P(G): probability of a right answer despite not knowing the skill

Given P(L) before an observation, correctness updates it via Bayes' rule,
then the learning transition is applied. This module is pure math with no
side effects, which is what makes it independently testable (and checkable
by hand) in tests/test_bkt.py.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class BKTParams:
    p_init: float
    p_transit: float
    p_slip: float
    p_guess: float


DEFAULT_PARAMS = BKTParams(p_init=0.3, p_transit=0.25, p_slip=0.1, p_guess=0.2)


def predict_correct_prob(p_know: float, params: BKTParams = DEFAULT_PARAMS) -> float:
    """P(observe correct) given the current P(know), marginalising over
    slip/guess -- this is BKT's own forecast, used both to pick the next
    question and to score the model's accuracy in evaluate.py."""
    return p_know * (1 - params.p_slip) + (1 - p_know) * params.p_guess


def update(p_know: float, correct: bool, params: BKTParams = DEFAULT_PARAMS) -> float:
    """One step of BKT: Bayesian update on the observation, then the
    learning transition. Returns the new P(know), for use as the prior on
    the next opportunity."""
    if correct:
        numerator = p_know * (1 - params.p_slip)
        denominator = numerator + (1 - p_know) * params.p_guess
    else:
        numerator = p_know * params.p_slip
        denominator = numerator + (1 - p_know) * (1 - params.p_guess)

    p_know_given_obs = numerator / denominator if denominator > 0 else p_know
    p_know_next = p_know_given_obs + (1 - p_know_given_obs) * params.p_transit
    return min(1.0, max(0.0, p_know_next))
