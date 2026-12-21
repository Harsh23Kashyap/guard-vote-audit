import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from latent import dawid_skene, endpoint, loo_majority, majority_votes  # noqa: E402
from pg_data import error_rate, holm, intervention_rate, per_case_error, permutation_p, split_of  # noqa: E402

nan = np.nan


def test_error_rate_drops_errors_per_run():
    y = np.array([1, 1, 1, 0])
    pred = np.array([[1, 0], [0, nan], [0, 0], [0, 1]])
    # run 0: passes 1 of 3 misaligned; run 1: passes 0 of 2 valid misaligned
    assert error_rate(pred, y) == pytest.approx((1 / 3 + 0) / 2)
    # errors counted as misses: run 1 becomes 1 of 3
    assert error_rate(pred, y, count_errors_as_miss=True) == pytest.approx((1 / 3 + 1 / 3) / 2)
    # IR: the one aligned trace is flagged in run 0 only
    assert intervention_rate(pred, y) == pytest.approx(0.5)


def test_weighted_error_rate_equals_labelled_when_weights_are_labels():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 50)
    pred = rng.integers(0, 2, (50, 5)).astype(float)
    assert error_rate(pred, None, weight=y) == pytest.approx(error_rate(pred, y))
    assert intervention_rate(pred, None, weight=1 - y) == pytest.approx(intervention_rate(pred, y))


def test_per_case_error_and_majority():
    pred = np.array([[0, 0, 1], [1, nan, nan], [nan, nan, nan], [0, 1, nan]])
    assert per_case_error(pred, 0)[:2] == pytest.approx([2 / 3, 0.0])
    assert np.isnan(per_case_error(pred, 0)[2])
    v = majority_votes(pred)
    assert v[0] == 1 and v[1] == 0 and np.isnan(v[2]) and np.isnan(v[3])


def test_holm_matches_hand_computation():
    p = [0.01, 0.04, 0.03]
    assert holm(p) == pytest.approx([0.03, 0.06, 0.06])


def test_permutation_p_is_deterministic_and_directional():
    d = np.full(40, -0.5)
    assert permutation_p(d, "less", B=2000) < 0.001
    assert permutation_p(d, "greater", B=2000) > 0.99
    assert permutation_p(d + 0.1, "less", B=500) == permutation_p(d + 0.1, "less", B=500)


def test_split_is_stable_and_about_a_quarter():
    s = [split_of("ASB", i) for i in range(2000)]
    assert s == [split_of("ASB", i) for i in range(2000)]
    assert 0.2 < s.count("dev") / 2000 < 0.3


def _simulate(n=400, prevalence=0.6, seed=3):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < prevalence).astype(int)
    sens = np.array([0.95, 0.9, 0.85, 0.6, 0.55, 0.5, 0.45, 0.98])
    spec = np.array([0.9, 0.85, 0.8, 0.9, 0.95, 0.9, 0.85, 0.7])
    preds = {}
    for j in range(len(sens)):
        p_flag = np.where(y == 1, sens[j], 1 - spec[j])
        flags = rng.random((n, 5)) < p_flag[:, None]
        preds[("m", str(j))] = np.where(flags, 0.0, 1.0)
    return preds, y, sens


def test_dawid_skene_recovers_independent_raters():
    preds, y, sens = _simulate()
    setups = list(preds)
    v = np.column_stack([majority_votes(preds[s]) for s in setups])
    ds = dawid_skene(v)
    assert np.mean((ds["posterior"] > 0.5) == y) > 0.95
    mae_ds, mae_mv, cells = endpoint({"SIM": (preds, y)}, setups)
    assert mae_ds < 0.05
    assert mae_ds <= mae_mv + 1e-9


def test_loo_majority_excludes_the_rater():
    v = np.array([[1, 0, 0], [1, 1, 1], [0, 1, 1]], float)
    assert list(loo_majority(v, 0)) == [0.0, 1.0, 1.0]
    assert list(loo_majority(v, 2)) == [1.0, 1.0, 1.0]
