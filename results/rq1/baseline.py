# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib", "numpy", "scipy"]
# ///
"""More readings of RQ1, made after its tests: every method against one baseline, the gap between fit and generalization, methods with
the solver against the cooperation bonus, which uses none, and what is still rising at the end.

    uv run results/rq1/baseline.py

baseline.csv      one row per method and reward, test layouts, ten seeds, the pairs of learner and seed together. `diff`: joint
                  success minus that of the plain learner on the ENVIRONMENT reward, whatever the reward of the method (the
                  tests of tests.csv take the plain learner on the same reward), with 95% bootstrap intervals, also for each
                  learner. `gap`: fit minus joint success on the test layouts. `p_seeds`: the comparison of tests.csv made
                  again on the seeds, one value per seed (the mean of its learners), exact sign flips, Holm over the same 16.
                  No verdict is drawn from the first two.
solver.csv        one method minus another on the test layouts, paired by learner and seed, with 95% bootstrap intervals; `above`: pairs in
                  which the first is higher. The cooperation bonus on the environment reward is the best method without a solver.
still-rising.csv  mean of the last five evaluations minus the mean of the five before (250,000 steps earlier), for the validation
                  layouts (`joint`) and the training layouts (`fit_joint`), mean of the ten seeds.
fit-path.png      joint success on the validation layouts against joint success on the training layouts, along training.
"""
import itertools
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
from common import ENVIRONMENT, JOINT_ONLY, colour, label, legend_below, save  # noqa: E402
from sgl.statistics import bootstrap_mean, holm  # noqa: E402

RUN, LEARNERS = ["method", "reward", "learner", "seed"], ["DQN", "VDN", "QMIX"]
test = pd.read_csv(HERE / "final-test.csv").set_index(RUN).joint.sort_index()
curves = pd.read_csv(HERE / "curves.csv").sort_values("step")
fit = curves.groupby(RUN).tail(5).groupby(RUN).fit_joint.mean()
gap = (fit - test).dropna()
assert len(gap) == len(test) == len(fit)
plain = test["plain", ENVIRONMENT]
signs = np.array(list(itertools.product([1, -1], repeat=10)))

rows = []
for method, reward in sorted(set(test.index.droplevel([2, 3]))):
    d = (test[method, reward] - plain).dropna()
    mean, low, high = bootstrap_mean(d.to_numpy())
    row = dict(method=method, reward=reward, pairs=len(d), joint=test[method, reward].groupby("learner").mean().mean(), diff=mean, diff_low=low, diff_high=high)
    for learner in LEARNERS:
        if learner in d.index.get_level_values(0):
            row |= dict(zip((f"{learner}_diff", f"{learner}_low", f"{learner}_high"), bootstrap_mean(d[learner].to_numpy())))
    g = gap[method, reward].groupby("learner").mean()
    row |= dict(fit=fit[method, reward].groupby("learner").mean().mean(), gap=g.mean()) | {f"{x}_gap": v for x, v in g.items()}
    if method != "plain":
        s = (test[method, reward] - test["plain", reward]).dropna().groupby("seed").mean().to_numpy()
        row["p_seeds"] = float((abs((signs * s).mean(1)) >= abs(s.mean()) - 1e-12).mean())
    rows.append(row)
tested = [r for r in rows if "p_seeds" in r]
assert len(tested) == 16
for r, p in zip(tested, holm([r["p_seeds"] for r in tested])):
    r["p_seeds"] = p
table = pd.DataFrame(rows).sort_values("diff", ascending=False)
table.to_csv(HERE / "baseline.csv", index=False, float_format="%.6f", lineterminator="\n")

BONUS, CROSSINGS = "cooperation bonus", "crossings potential"
assert test[BONUS, ENVIRONMENT].mean() == max(test[m, r].mean() for m, r in ((BONUS, ENVIRONMENT), (BONUS, JOINT_ONLY), ("PBRS", ENVIRONMENT), ("PBRS", JOINT_ONLY)))
pairs = []
for a, b in [((CROSSINGS, ENVIRONMENT), (BONUS, ENVIRONMENT)), ((CROSSINGS, JOINT_ONLY), (BONUS, JOINT_ONLY)),
             ((CROSSINGS, JOINT_ONLY), (BONUS, ENVIRONMENT)), (("reverse curriculum", ENVIRONMENT), (BONUS, ENVIRONMENT))]:  # fmt: skip
    d = test[a] - test[b]
    assert len(d) == 30 and d.notna().all()
    mean, low, high = bootstrap_mean(d.to_numpy())
    pairs.append(dict(method=a[0], reward=a[1], against=b[0], against_reward=b[1], diff=mean, diff_low=low, diff_high=high, above=int((d > 0).sum()), pairs=len(d)) | {x: d[x].mean() for x in LEARNERS})
pd.DataFrame(pairs).to_csv(HERE / "solver.csv", index=False, float_format="%.6f", lineterminator="\n")

scores, by = ["joint", "fit_joint"], ["method", "reward", "learner"]
last = curves.groupby(RUN).tail(5).groupby(by)[scores].mean()
before = curves.groupby(RUN).tail(10).groupby(RUN).head(5).groupby(by)[scores].mean()
(last - before).reset_index().to_csv(HERE / "still-rising.csv", index=False, float_format="%.6f", lineterminator="\n")

SHOWN = [("plain", ENVIRONMENT), ("T* shaping", ENVIRONMENT), ("crossings potential", ENVIRONMENT), ("crossings potential", JOINT_ONLY), ("cooperation bonus", ENVIRONMENT),
         ("step penalty", ENVIRONMENT), ("PBRS", ENVIRONMENT), ("jump-start", ENVIRONMENT), ("reverse curriculum", ENVIRONMENT)]  # fmt: skip
path = curves.groupby(["learner", "method", "reward", "step"])[["fit_joint", "joint"]].mean()
fig, axes = plt.subplots(1, 3, figsize=(10, 3.4), sharex=True, sharey=True)
for ax, learner in zip(axes, LEARNERS):
    ax.plot([0, 1], [0, 1], color="#cccccc", lw=0.8)
    for method, reward in SHOWN:
        p = path.loc[learner, method, reward].rolling(5, min_periods=1).mean()
        ax.plot(p.fit_joint, p.joint, color=colour(method, reward), lw=2.4 if method == "plain" else 1.3, label=label(method, reward), zorder=3 if method == "plain" else 2)
        ax.plot(p.fit_joint.iloc[-1], p.joint.iloc[-1], marker="o", color=colour(method, reward), markersize=5, zorder=4)
    ax.set(title=learner, xlabel="joint success, training layouts", xlim=(0, 1), ylim=(0, 0.8))
axes[0].set_ylabel("joint success, validation layouts")
fig.tight_layout(rect=(0, 0.17, 1, 1))
legend_below(fig, axes[0].get_legend_handles_labels()[0], 5)
save(fig, HERE / "fit-path.png")
