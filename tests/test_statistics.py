"""The statistical tests, on cases small enough to do by hand."""
import numpy as np
import pytest

from sgl import statistics


def test_holm_by_hand():
    assert statistics.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])  # 3 x 0.01, then 2 x 0.03, then at least that
    assert statistics.holm([0.01] + [1.0] * 9) == pytest.approx([0.1] + [1.0] * 9)  # pending comparisons count with p = 1


def test_permutation_test_by_hand():
    # 3 against 3: 20 ways to split; only the two extreme splits are as far apart as these
    assert statistics.permutation_p([1, 2, 3], [7, 8, 9]) == pytest.approx(2 / 20)
    assert statistics.permutation_p([1, 2, 3], [1, 2, 3]) == 1


def test_sign_flip_test_by_hand():
    assert statistics.sign_flip_p([0.1, 0.2, 0.3]) == pytest.approx(2 / 8)  # all plus and all minus
    assert statistics.sign_flip_p([0.1, -0.1]) == 1
    assert statistics.sign_flip_p([0.1] * 10) == pytest.approx(2 / 2**10)  # the smallest p of 10 pairs
    assert statistics.sign_flip_p([0.1] * 30) == pytest.approx(1 / (1 + statistics.SAMPLES))  # random flips above 20 pairs


def test_a_family_of_unpaired_comparisons():
    rng = np.random.default_rng(0)
    low, high = rng.normal(0.2, 0.02, 10), rng.normal(0.6, 0.02, 10)
    rows = statistics.family({"better": (high, low), "worse": (low, high), "same": (low, low + 0.001), "pending": (high[:9], low)}, seeds=10, margin=0.1)
    assert {k: r["verdict"] for k, r in rows.items()} == {"better": "better", "worse": "worse", "same": "not separated", "pending": "pending"}
    assert rows["pending"]["p"] == 1 and rows["better"]["p_holm"] >= rows["better"]["p"]


def test_a_family_of_paired_comparisons():
    rng = np.random.default_rng(0)
    pool = {(l, s): rng.random() for l in "abc" for s in range(10)}  # what the layouts of a seed do to every method
    plain = dict(pool)
    better = {k: v + 0.1 + 0.01 * rng.standard_normal() for k, v in pool.items()}
    same = {k: v + 0.01 * rng.standard_normal() for k, v in pool.items()}
    late = {k: v + 0.1 for k, v in pool.items() if k[1] < 9}  # one seed is not finished
    two = {k: v + 0.1 for k, v in pool.items() if k[0] != "c"}  # a method that two of the learners run
    rows = statistics.paired_family({"better": (better, plain), "same": (same, plain), "late": (late, plain), "two": (two, plain)}, {"better": 30, "same": 30, "late": 30, "two": 20})
    assert {k: r["verdict"] for k, r in rows.items()} == {"better": "better", "same": "not separated", "late": "pending", "two": "better"}
    assert rows["better"]["pairs"] == 30 and rows["two"]["pairs"] == 20 and 0.09 < rows["better"]["a_low"] < rows["better"]["a_high"] < 0.11


def test_the_verdict_follows_the_tested_difference():
    # one large outlier: the mean says B is higher, the interquartile mean says A is
    row = dict(p_holm=0.001, diff_iqm=0.2, diff_mean=-0.05)
    assert statistics.decide(row, margin=0.1) == "not separated"
    assert statistics.decide(dict(row, diff_mean=0.05), margin=0.1) == "better"


def test_learners_together_permuted_within_each_learner():
    """Three runs a side on two learners: 20 x 20 splits, two of them as far apart as the one given."""
    a, b = {"x": [4, 5, 6], "y": [14, 15, 16]}, {"x": [1, 2, 3], "y": [11, 12, 13]}
    assert abs(statistics.stratified_p(a, b) - 2 / 400) < 0.001
    assert statistics.stratified_p(a, a) == 1.0
    low = {l: [v + 0.01 * i for i in range(10)] for l, v in (("x", 0.2), ("y", 0.6))}
    high = {l: [s + 0.3 for s in v] for l, v in low.items()}
    late = high | {"y": high["y"][:9]}  # one seed is not finished
    rows = statistics.pooled_family({"up": (high, low), "down": (low, high), "same": (low, low), "late": (late, low)}, 10, 0.1)
    assert [r["verdict"] for r in rows.values()] == ["better", "worse", "not separated", "pending"]
