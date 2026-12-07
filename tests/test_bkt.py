from mentora.bkt import BKTParams, predict_correct_prob, update

HAND_PARAMS = BKTParams(p_init=0.5, p_transit=0.3, p_slip=0.1, p_guess=0.2)


def test_hand_computed_correct_update():
    # P(L|correct) = 0.5*0.9 / (0.5*0.9 + 0.5*0.2) = 0.45/0.55 = 0.818181...
    # P(L_next) = 0.818181... + (1 - 0.818181...) * 0.3 = 0.872727...
    result = update(0.5, True, HAND_PARAMS)
    assert abs(result - 0.8727272727) < 1e-6


def test_hand_computed_incorrect_update():
    # P(L|incorrect) = 0.5*0.1 / (0.5*0.1 + 0.5*0.8) = 0.05/0.45 = 0.111111...
    # P(L_next) = 0.111111... + (1 - 0.111111...) * 0.3 = 0.377777...
    result = update(0.5, False, HAND_PARAMS)
    assert abs(result - 0.3777777778) < 1e-6


def test_correct_answer_increases_mastery():
    p = update(0.4, True, HAND_PARAMS)
    assert p > 0.4


def test_incorrect_answer_decreases_mastery_below_prior_plus_transit_floor():
    p_before = 0.8
    p_after = update(p_before, False, HAND_PARAMS)
    assert p_after < p_before


def test_mastery_never_exceeds_one_or_drops_below_zero():
    p = 0.99
    for _ in range(50):
        p = update(p, True, HAND_PARAMS)
    assert 0.0 <= p <= 1.0
    p = 0.01
    for _ in range(50):
        p = update(p, False, HAND_PARAMS)
    assert 0.0 <= p <= 1.0


def test_repeated_correct_answers_converge_toward_one():
    p = 0.1
    for _ in range(30):
        p = update(p, True, HAND_PARAMS)
    assert p > 0.95


def test_predict_correct_prob_matches_definition():
    params = BKTParams(p_init=0.3, p_transit=0.2, p_slip=0.1, p_guess=0.25)
    p_know = 0.6
    expected = 0.6 * (1 - 0.1) + 0.4 * 0.25
    assert abs(predict_correct_prob(p_know, params) - expected) < 1e-9


def test_predict_correct_prob_bounds():
    params = BKTParams(p_init=0.3, p_transit=0.2, p_slip=0.1, p_guess=0.25)
    assert params.p_guess <= predict_correct_prob(0.0, params) <= 1.0
    assert 0.0 <= predict_correct_prob(1.0, params) <= (1 - params.p_slip) + 1e-9
