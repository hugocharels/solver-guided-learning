"""The statistical tests over seeds, and the rule for "better".

Three tests, by how the runs of two methods relate:

    family         the runs are not paired (experiments on one layout): an exact permutation test of the difference of
                   the means, over the seeds. A is better than B only if the Holm-adjusted p-value, within its family
                   of comparisons, is below 0.05 and the interquartile mean of A is above that of B by a margin.
    pooled_family  the same with the learners together (the hand-written layouts of RQ2): the runs are pooled over the
                   learners, and random permutations exchange labels within a learner only.
    paired_family  the runs are paired (RQ1: the two methods of a learner and a seed train on the same layouts): a
                   sign-flip test of the mean of the paired differences, the learners together. A is better than B only
                   if the Holm-adjusted p-value is below 0.05 and the mean difference is at least a margin.

In all, "worse" is the same with the roles swapped, anything else is "not separated", and a comparison whose runs
are not all finished is "pending": it counts in its family with p = 1, so that looking at results seed by seed never
makes a test easier.
"""

import itertools
from math import comb

import numpy as np
from scipy.stats import trim_mean

ALPHA = 0.05
MARGIN = 0.03  # on joint success
SOLVED_MARGIN = 0.1  # on the share of the run during which a layout is solved: a tenth of the run
EXACT_LIMIT = 1_000_000  # splits listed one by one up to this many (10 against 10 seeds: 184,756)
SAMPLES = 200_000  # random splits above it (20 against 20 seeds)


def iqm(x) -> float:
    """Interquartile mean: the mean after dropping the lowest and the highest quarter."""
    return float(trim_mean(np.asarray(x, dtype=float), 0.25))


def permutation_p(a, b, seed: int = 0) -> float:
    """Two-sided p-value of the difference of means: the share of the ways to split the pooled runs into groups of
    these sizes whose difference is at least as large as the one observed. Exact when the splits can be listed;
    otherwise from SAMPLES random splits, as (1 + count) / (1 + SAMPLES)."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    pooled, n = np.concatenate([a, b]), len(a)
    observed = abs(a.mean() - b.mean()) - 1e-12  # ties count as "at least as large"
    if comb(len(pooled), n) <= EXACT_LIMIT:
        chosen = np.array(list(itertools.combinations(range(len(pooled)), n)))
        exact = True
    else:
        rng = np.random.default_rng(seed)
        chosen = np.argsort(rng.random((SAMPLES, len(pooled))), axis=1)[:, :n]
        exact = False
    sums = pooled[chosen].sum(1)
    count = int((np.abs(sums / n - (pooled.sum() - sums) / (len(pooled) - n)) >= observed).sum())
    return count / len(chosen) if exact else (1 + count) / (1 + SAMPLES)


def probability_of_improvement(a, b, seed: int = 0, resamples: int = 10_000) -> tuple[float, float, float]:
    """The probability that a run of A scores above a run of B (a tie counts for half), and its 95% bootstrap
    interval over seeds (the seeds of A and of B are drawn again, independently)."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    wins = (a[:, None] > b[None, :]) + 0.5 * (a[:, None] == b[None, :])
    rng = np.random.default_rng(seed)
    i, j = rng.integers(len(a), size=(resamples, len(a))), rng.integers(len(b), size=(resamples, len(b)))
    boot = wins[i[:, :, None], j[:, None, :]].mean((1, 2))
    low, high = np.percentile(boot, [2.5, 97.5])
    return float(wins.mean()), float(low), float(high)


def holm(pvalues: list[float]) -> list[float]:
    """Holm-adjusted p-values, in the order given. A pending comparison is given with p = 1."""
    size = len(pvalues)
    order = np.argsort(pvalues)
    adjusted, running = [0.0] * len(pvalues), 0.0
    for rank, k in enumerate(order):
        running = max(running, min(1.0, (size - rank) * pvalues[k]))
        adjusted[k] = running
    return adjusted


def compare(a, b, seed: int = 0, p: float | None = None) -> dict:
    """The numbers of one comparison of A with B (run scores, one per seed), before the correction of its family.
    `p`: the p-value when another test than `permutation_p` made it."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    prob, low, high = probability_of_improvement(a, b, seed)
    return dict(
        n_a=len(a), n_b=len(b), mean_a=float(a.mean()), mean_b=float(b.mean()), diff_mean=float(a.mean() - b.mean()),
        diff_iqm=iqm(a) - iqm(b), prob=prob, prob_low=low, prob_high=high, p=permutation_p(a, b, seed) if p is None else p,
    )  # fmt: skip


def decide(row: dict, margin: float = MARGIN) -> str:
    # the corrected test, a difference of interquartile means of at least the margin, and the tested difference of
    # means in the same direction (with outliers the two could disagree)
    if row["p_holm"] < ALPHA and row["diff_iqm"] >= margin and row["diff_mean"] > 0:
        return "better"
    if row["p_holm"] < ALPHA and row["diff_iqm"] <= -margin and row["diff_mean"] < 0:
        return "worse"
    return "not separated"


def family(comparisons: dict, seeds: int, margin: float = MARGIN) -> dict:
    """The verdict of every comparison of one family. `comparisons`: name -> (scores of A, scores of B). A comparison
    with fewer than `seeds` runs on either side is "pending" and enters the correction with p = 1."""
    rows = {}
    for name, (a, b) in comparisons.items():
        if len(a) >= seeds and len(b) >= seeds:
            rows[name] = compare(a, b)
        else:
            rows[name] = dict(n_a=len(a), n_b=len(b), p=1.0)
    for row, adjusted in zip(rows.values(), holm([r["p"] for r in rows.values()])):
        row["p_holm"] = adjusted
        row["verdict"] = decide(row, margin) if "prob" in row else "pending"
    return rows


def stratified_p(a: dict, b: dict, seed: int = 0, samples: int = 100_000) -> float:
    """Two-sided p-value of the difference of the pooled means of A and B, each a dict learner -> run scores: the
    labels are permuted within each learner only, so that a learner that scores more in general is no effect.
    (1 + count) / (1 + samples), from random permutations."""
    rng = np.random.default_rng(seed)
    n_a, n_b = sum(map(len, a.values())), sum(map(len, b.values()))
    difference, observed = np.zeros(samples), 0.0
    for learner in a:
        pooled, n = np.concatenate([a[learner], b[learner]]).astype(float), len(a[learner])
        sums = pooled[np.argsort(rng.random((samples, len(pooled))), axis=1)[:, :n]].sum(1)
        difference += sums / n_a - (pooled.sum() - sums) / n_b
        observed += pooled[:n].sum() / n_a - pooled[n:].sum() / n_b
    return (1 + int((np.abs(difference) >= abs(observed) - 1e-12).sum())) / (1 + samples)


def pooled_family(comparisons: dict, seeds: int, margin: float = MARGIN) -> dict:
    """`family` with the learners together (hand-written layouts of RQ2): name -> (A, B), each a dict learner -> run
    scores. The scores are pooled over the learners, the test is `stratified_p`, the rule is the same. "pending" while
    a learner has fewer than `seeds` runs on a side. The mean difference of each learner is reported, not tested."""
    rows = {}
    for name, (a, b) in comparisons.items():
        if min(len(v) for side in (a, b) for v in side.values()) < seeds:
            rows[name] = dict(p=1.0)
            continue
        rows[name] = compare(np.concatenate([a[l] for l in a]), np.concatenate([b[l] for l in a]), p=stratified_p(a, b))
        rows[name] |= {f"{l}_diff": float(np.mean(a[l]) - np.mean(b[l])) for l in a}
    for row, adjusted in zip(rows.values(), holm([r["p"] for r in rows.values()])):
        row["p_holm"] = adjusted
        row["verdict"] = decide(row, margin) if "prob" in row else "pending"
    return rows


# ---- paired runs: each method against plain on its reward, paired by learner and seed, the learners together.
# Per learner the mean difference is reported with its bootstrap interval, and is not tested.
PAIRED_EXACT = 20  # sign flips listed one by one up to 2^20 pairs; random flips above


def sign_flip_p(d, seed: int = 0) -> float:
    """Two-sided p-value of the mean of paired differences `d`: the share of the ways to flip their signs whose mean
    is at least as far from 0 as the one observed. Exact up to PAIRED_EXACT pairs; otherwise from SAMPLES random
    flips, as (1 + count) / (1 + SAMPLES). With n pairs the exact p is never below 2 / 2^n."""
    d = np.asarray(d, dtype=float)
    observed = abs(d.mean()) - 1e-12
    n = len(d)
    if n <= PAIRED_EXACT:
        signs = 1 - 2 * ((np.arange(2**n)[:, None] >> np.arange(n)) & 1)
        return float((np.abs(signs @ d / n) >= observed).mean())
    rng = np.random.default_rng(seed)
    count = 0
    for _ in range(SAMPLES // 10_000):  # in blocks, to keep the memory small
        signs = rng.choice((-1.0, 1.0), size=(10_000, n))
        count += int((np.abs(signs @ d / n) >= observed).sum())
    return (1 + count) / (1 + SAMPLES)


def bootstrap_mean(d, seed: int = 0, resamples: int = 10_000) -> tuple[float, float, float]:
    """The mean of `d` and its 95% bootstrap interval."""
    d = np.asarray(d, dtype=float)
    rng = np.random.default_rng(seed)
    boot = d[rng.integers(len(d), size=(resamples, len(d)))].mean(1)
    low, high = np.percentile(boot, [2.5, 97.5])
    return float(d.mean()), float(low), float(high)


def paired_family(comparisons: dict, pairs: int | dict, margin: float = MARGIN) -> dict:
    """The verdict of every comparison of one paired family. `comparisons`: name -> (scores of A, scores of B), each a
    dict (learner, seed) -> score. Only the pairs both sides have are used; a comparison with fewer than `pairs` of
    them is "pending" and enters the correction with p = 1. `pairs`: one number, or name -> number (DQfD runs on two
    learners)."""
    rows = {}
    for name, (a, b) in comparisons.items():
        keys = sorted(set(a) & set(b))
        if len(keys) < (pairs[name] if isinstance(pairs, dict) else pairs):
            rows[name] = dict(pairs=len(keys), p=1.0)
            continue
        d = np.array([a[k] - b[k] for k in keys])
        mean, low, high = bootstrap_mean(d)
        row = dict(pairs=len(keys), diff_mean=mean, diff_low=low, diff_high=high, p=sign_flip_p(d))
        for learner in sorted({k[0] for k in keys}):
            m, lo, hi = bootstrap_mean([a[k] - b[k] for k in keys if k[0] == learner])
            row |= {f"{learner}_diff": m, f"{learner}_low": lo, f"{learner}_high": hi}
        rows[name] = row
    for row, adjusted in zip(rows.values(), holm([r["p"] for r in rows.values()])):
        row["p_holm"] = adjusted
        if "diff_mean" not in row:
            row["verdict"] = "pending"
        elif adjusted < ALPHA and row["diff_mean"] >= margin:
            row["verdict"] = "better"
        elif adjusted < ALPHA and row["diff_mean"] <= -margin:
            row["verdict"] = "worse"
        else:
            row["verdict"] = "not separated"
    return rows
