from mentora.evaluate import sweep


def test_sweep_is_deterministic_for_same_seed():
    a = sweep(n_students=50, seed=1)
    b = sweep(n_students=50, seed=1)
    assert a == b


def test_bkt_beats_naive_baseline_on_brier_score():
    result = sweep(n_students=300, seed=7)
    assert result["bkt_brier_score"] < result["naive_baseline_brier_score"]
    assert result["bkt_improvement_pct"] > 0


def test_final_mastery_classification_accuracy_is_high():
    result = sweep(n_students=300, seed=7)
    assert result["final_mastery_classification_accuracy_pct"] > 90


def test_sweep_observation_count_matches_students_times_opportunities():
    result = sweep(n_students=20, n_opportunities=10, seed=3)
    assert result["n_observations"] == 20 * 10
