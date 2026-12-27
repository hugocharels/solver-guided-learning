# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib"]
# ///
"""The figures of the short runs of RQ2, from the table of this folder.

    uv run results/rq2-short-runs/plot.py

curves.csv.gz  one row per run and evaluation: layout, learner, method, reward, seed, step, joint (1 if the greedy
               policy solves the layout at that evaluation), exit_rate, death. Runs of 50,000 steps on one layout, an
               evaluation every 1,000 steps, DQN, VDN and QMIX, seeds 0 to 9.
tests.csv      written by tests.py: each method against the plain learner on its reward, per layout.

gain.png             the difference of tests.csv: the share of the run during which the layout is solved, method minus
                     plain on the same reward, with the verdict of the test.
solved-mean.png      the share of the seeds whose last evaluation is solved, mean of the learners.
solved.png           the same for each learner.
curves-mean.png      the share of the seeds that solve the layout at each evaluation, mean of the learners.
curves-<learner>.png the same for each learner.

In a mean of the learners each learner counts once.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common import ENVIRONMENT, JOINT_ONLY, colour, legend_below, save, steps_axis, trailing  # noqa: E402

LEARNERS = ["DQN", "VDN", "QMIX"]
LAYOUTS = ["reference", "temptation", "exposure", "detour", "hazard", "late help", "mutual dependence", "crossed exit"]
BASELINES = ["plain", "plain, dead-end termination"]
REWARD_TERMS = ["T* shaping", "crossings potential", "cooperation bonus", "step penalty", "PBRS"]
OTHERS = ["jump-start", "reverse curriculum", "demonstration replay"]
METHODS = [*BASELINES, *REWARD_TERMS, *OTHERS]
REWARDS = [ENVIRONMENT, JOINT_ONLY]

curves = pd.read_csv(HERE / "curves.csv.gz")
seeds = curves.groupby(["learner", "reward", "method"]).seed.nunique().groupby("learner").agg(["min", "max"])  # a learner's methods do not all have the same seeds
SEEDS = "seeds: " + ", ".join(f"{l} {lo}" if lo == hi else f"{l} {lo} to {hi}" for l, (lo, hi) in seeds.loc[LEARNERS].iterrows())
# the share of the seeds that solve the layout at each evaluation, per learner; then the mean of the learners
by_learner = curves.groupby(["learner", "reward", "method", "layout", "step"]).joint.mean()
mean = by_learner.groupby(["reward", "method", "layout", "step"]).mean()
last = curves.step.max()


def table(solved: pd.Series, reward: str) -> pd.DataFrame:
    """Methods by layouts: the share of the seeds whose last evaluation is solved."""
    return solved[reward].xs(last, level="step").unstack("layout").loc[METHODS, LAYOUTS]


def heatmaps(axes, solved: pd.Series, name: str):
    tables = [table(solved, ENVIRONMENT), table(solved, JOINT_ONLY)]
    tables.append(tables[1] - tables[0])
    titles = [ENVIRONMENT, JOINT_ONLY, f"{JOINT_ONLY} minus {ENVIRONMENT}"]
    for ax, t, title, difference in zip(axes, tables, titles, (False, False, True)):
        image = ax.imshow(t.values, cmap="RdBu" if difference else "Blues", vmin=-1 if difference else 0, vmax=1, aspect="auto")
        for (i, j), v in pd.DataFrame(t.values).stack().items():
            text = f"{v:+.2f}" if difference else f"{v:.2f}"
            ax.text(j, i, text.replace("0.", "."), ha="center", va="center", fontsize=6.5, color="white" if abs(v) > 0.6 else "black")
        ax.set_title(f"{name}: {title}", fontsize=9)
        ax.set_xticks(range(len(LAYOUTS)), LAYOUTS, rotation=40, ha="right", fontsize=7)
        ax.set_yticks(range(len(METHODS)), METHODS if ax is axes[0] else [""] * len(METHODS), fontsize=8)
        ax.figure.colorbar(image, ax=ax, fraction=0.046, pad=0.03)


def curves_figure(solved: pd.Series, name: str, path: Path):
    """One row of panels per group of methods and reward, one column per layout. The two baselines on the reward of
    the row are in every panel."""
    rows = [(group, methods, reward) for group, methods in (("reward terms", REWARD_TERMS), ("start state and data", OTHERS)) for reward in REWARDS]
    fig, axes = plt.subplots(len(rows), len(LAYOUTS), figsize=(16, 9), sharex=True, sharey=True)
    handles = {}
    for row, (group, methods, reward) in zip(axes, rows):
        for ax, layout in zip(row, LAYOUTS):
            for method in [*BASELINES, *methods]:
                line = trailing(solved[reward, method, layout])
                (h,) = ax.plot(line.index, line.values, color=colour(method), lw=1.5 if method in BASELINES else 1.8, label=method)
                handles[method] = h
            steps_axis(ax)
            ax.set_ylim(-0.03, 1.03)
        row[0].set_ylabel(f"{group}\n{reward}", fontsize=8)
    for ax, layout in zip(axes[0], LAYOUTS):
        ax.set_title(layout, fontsize=10)
    fig.suptitle(f"{name}: share of the seeds that solve the layout (greedy policy, every 1,000 steps, mean of the last 5 evaluations; {SEEDS})", fontsize=10)
    fig.supxlabel("training steps", y=0.075)
    legend_below(fig, [handles[m] for m in METHODS], 5)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    save(fig, path)


# gain.png
tests = pd.read_csv(HERE / "tests.csv")
fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), sharey=True)
for ax, reward in zip(axes, REWARDS):
    of = tests[tests.reward == reward].set_index(["method", "layout"])
    gain, verdict = (of[c].unstack().loc[METHODS[1:], LAYOUTS] for c in ("diff_mean", "verdict"))
    image = ax.imshow(gain.values, cmap="RdBu", vmin=-0.8, vmax=0.8, aspect="auto")
    for (i, j), v in pd.DataFrame(gain.values).stack().items():
        separated = verdict.values[i, j] != "not separated"
        ax.text(j, i, f"{v:+.2f}" + ("*" if separated else ""), ha="center", va="center", fontsize=8, fontweight="bold" if separated else "normal", color="white" if abs(v) > 0.5 else "black" if separated else "#777777")
    plain = of.mean_b.groupby("layout").first()
    ax.set_xticks(range(len(LAYOUTS)), [f"{l}\n(plain {plain[l]:.2f})" for l in LAYOUTS], rotation=40, ha="right", fontsize=8)
    ax.set_yticks(range(len(METHODS) - 1), METHODS[1:], fontsize=9)
    ax.set_title(reward, fontsize=10)
fig.colorbar(image, ax=axes, fraction=0.025, pad=0.02)
fig.suptitle("Share of the run during which the layout is solved: method minus plain on the same reward (* better or worse by the test)", fontsize=10)
save(fig, HERE / "gain.png")

# solved-mean.png
fig, axes = plt.subplots(1, 3, figsize=(15, 5))
heatmaps(axes, mean, "Mean of the learners")
fig.suptitle(f"Layout solved at the last evaluation ({last:,} steps): share of the seeds ({SEEDS})", fontsize=10)
fig.tight_layout()
save(fig, HERE / "solved-mean.png")

# solved.png
fig, axes = plt.subplots(len(LEARNERS), 3, figsize=(15, 4.4 * len(LEARNERS)))
for row, learner in zip(axes, LEARNERS):
    heatmaps(row, by_learner[learner], learner)
fig.suptitle(f"Layout solved at the last evaluation ({last:,} steps): share of the seeds, per learner ({SEEDS})", fontsize=10, y=1.0)
fig.tight_layout()
save(fig, HERE / "solved.png")

curves_figure(mean, "Mean of the learners", HERE / "curves-mean.png")
for learner in LEARNERS:
    curves_figure(by_learner[learner], learner, HERE / f"curves-{learner}.png")
