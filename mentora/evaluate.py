"""Held-out check of the BKT tracker: simulate synthetic students with a
hidden ground-truth knowledge state that evolves with the same transition
probability BKT assumes (a calibration check under the model's own
generative assumptions, not a real-world robustness claim -- see README),
then compare BKT's per-step predicted P(correct) against a naive baseline
using Brier score (lower is better), and measure how often BKT's final
mastery estimate correctly classifies the hidden ground truth.
"""
import random

from .bkt import DEFAULT_PARAMS, predict_correct_prob, update

N_STUDENTS = 300
N_OPPORTUNITIES = 12


def _simulate_student(rng: random.Random, params=DEFAULT_PARAMS, n_opportunities: int = N_OPPORTUNITIES):
    true_know = rng.random() < params.p_init
    p_know_bkt = params.p_init
    running_correct = 0
    running_total = 0

    rows = []
    for _ in range(n_opportunities):
        correct = (rng.random() < (1 - params.p_slip)) if true_know else (rng.random() < params.p_guess)

        bkt_pred = predict_correct_prob(p_know_bkt, params)
        naive_pred = (running_correct / running_total) if running_total > 0 else 0.5

        rows.append({"correct": correct, "bkt_pred": bkt_pred, "naive_pred": naive_pred, "true_know": true_know})

        p_know_bkt = update(p_know_bkt, correct, params)
        running_correct += int(correct)
        running_total += 1
        if not true_know and rng.random() < params.p_transit:
            true_know = True

    return rows, p_know_bkt, true_know


def _brier(rows, key):
    return sum((r[key] - float(r["correct"])) ** 2 for r in rows) / len(rows)


def sweep(n_students: int = N_STUDENTS, n_opportunities: int = N_OPPORTUNITIES, seed: int = 7) -> dict:
    rng = random.Random(seed)
    all_rows = []
    correct_final_classifications = 0

    for _ in range(n_students):
        rows, final_p_know, true_know = _simulate_student(rng, n_opportunities=n_opportunities)
        all_rows.extend(rows)
        predicted_knows = final_p_know >= 0.5
        if predicted_knows == true_know:
            correct_final_classifications += 1

    bkt_brier = round(_brier(all_rows, "bkt_pred"), 4)
    naive_brier = round(_brier(all_rows, "naive_pred"), 4)
    return {
        "n_students": n_students, "n_opportunities": n_opportunities,
        "n_observations": len(all_rows),
        "bkt_brier_score": bkt_brier,
        "naive_baseline_brier_score": naive_brier,
        "bkt_improvement_pct": round(100 * (naive_brier - bkt_brier) / naive_brier, 2) if naive_brier else None,
        "final_mastery_classification_accuracy_pct": round(100 * correct_final_classifications / n_students, 2),
    }
