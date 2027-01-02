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

In a mean of the learners each learner counts once. Every figure of the article is drawn at the size it has on the page
(text width 5.7 inches, 7.2 on a page with small margins), so that a font size here is the one that is printed.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common import ENVIRONMENT, JOINT_ONLY, colour, save, steps_axis, trailing  # noqa: E402

LEARNERS = ["DQN", "VDN", "QMIX"]
LAYOUTS = ["reference", "temptation", "exposure", "detour", "hazard", "late help", "mutual dependence", "crossed exit"]
BASELINES = ["plain", "plain, dead-end termination"]
REWARD_TERMS = ["T* shaping", "crossings potential", "cooperation bonus", "step penalty", "PBRS"]
OTHERS = ["jump-start", "reverse curriculum", "demonstration replay"]
METHODS = [*BASELINES, *REWARD_TERMS, *OTHERS]
REWARDS = [ENVIRONMENT, JOINT_ONLY]
TWO_LINES = {"plain, dead-end termination": "plain, dead-end\ntermination"}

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


def heatmaps(axes, solved: pd.Series, name: str, digits: int = 2, size: float = 8, names: bool = True):
    """`names`: write the layouts under the panels."""
    tables = [table(solved, ENVIRONMENT), table(solved, JOINT_ONLY)]
    tables.append(tables[1] - tables[0])
    titles = [ENVIRONMENT, JOINT_ONLY, "difference"]  # joint exit only minus environment reward
    for ax, t, title, difference in zip(axes, tables, titles, (False, False, True)):
        ax.imshow(t.values, cmap="RdBu" if difference else "Blues", vmin=-1 if difference else 0, vmax=1, aspect="auto")
        for (i, j), v in pd.DataFrame(t.values).stack().items():
            text = f"{v:+.{digits}f}" if difference else f"{v:.{digits}f}"
            ax.text(j, i, text.replace("0.", "."), ha="center", va="center", fontsize=size, color="white" if abs(v) > 0.6 else "black")
        ax.set_title(f"{name}: {title}", fontsize=9)
        ax.set_xticks(range(len(LAYOUTS)), LAYOUTS if names else [""] * len(LAYOUTS), rotation=45, ha="right", rotation_mode="anchor", fontsize=8)
        ax.set_yticks(range(len(METHODS)), [TWO_LINES.get(m, m) for m in METHODS] if ax is axes[0] else [""] * len(METHODS), fontsize=8)
        ax.get_yticklabels()[1].set(fontsize=7, linespacing=0.8)


def curves_figure(solved: pd.Series, path: Path):
    """One row of panels per layout, one column per group of methods and reward. The two baselines on the reward of
    the column are in every panel."""
    columns = [(group, methods, reward) for group, methods in (("reward terms", REWARD_TERMS), ("start state and data", OTHERS)) for reward in REWARDS]
    fig, axes = plt.subplots(len(LAYOUTS), len(columns), figsize=(7.2, 8.7), sharex=True, sharey=True)
    handles = {}
    for row, layout in zip(axes, LAYOUTS):
        for ax, (_, methods, reward) in zip(row, columns):
            for method in [*BASELINES, *methods]:
                line = trailing(solved[reward, method, layout])
                (h,) = ax.plot(line.index, line.values, color=colour(method), lw=2.4 if method in BASELINES else 1.3, label=method)
                handles[method] = h
            steps_axis(ax)
            ax.set_ylim(-0.04, 1.04)
            ax.tick_params(labelsize=7.5)
        row[0].set_ylabel(layout.replace(" ", "\n"), fontsize=8.5)
    for ax, (group, _, reward) in zip(axes[0], columns):
        ax.set_title(f"{group},\n{reward}", fontsize=8.5)
    fig.supxlabel("training steps", y=0.077, fontsize=8.5)
    fig.legend(handles=[handles[m] for m in METHODS], loc="lower center", ncol=4, frameon=False, fontsize=8)
    fig.tight_layout(rect=(0, 0.085, 1, 1), h_pad=0.4, w_pad=0.6)
    save(fig, path, 250)


# gain.png: the first row of a panel is the plain learner's own share, the others a method minus plain
tests = pd.read_csv(HERE / "tests.csv")
fig, axes = plt.subplots(2, 1, figsize=(5.7, 5.9), sharex=True, layout="constrained")
for ax, reward in zip(axes, REWARDS):
    of = tests[tests.reward == reward].set_index(["method", "layout"])
    gain, verdict = (of[c].unstack().loc[METHODS[1:], LAYOUTS] for c in ("diff_mean", "verdict"))
    plain = of.mean_b.groupby("layout").first()[LAYOUTS]
    ax.imshow([[float("nan")] * len(LAYOUTS), *gain.values], cmap="RdBu", vmin=-0.8, vmax=0.8, aspect="auto")
    for j, v in enumerate(plain):
        ax.text(j, 0, f"{v:.2f}", ha="center", va="center", fontsize=8)
    for (i, j), v in pd.DataFrame(gain.values).stack().items():
        separated = verdict.values[i, j] != "not separated"
        ax.text(j, i + 1, f"{v:+.2f}" + ("*" if separated else ""), ha="center", va="center", fontsize=7.5, fontweight="bold" if separated else "normal", color="white" if abs(v) > 0.5 else "black" if separated else "#666666")
    ax.axhline(0.5, color="black", lw=1)
    ax.set_xticks(range(len(LAYOUTS)), [l.replace(" ", "\n") for l in LAYOUTS], fontsize=7)
    ax.set_yticks(range(len(METHODS)), ["plain (share)", *(TWO_LINES.get(m, m) for m in METHODS[1:])], fontsize=8)
    ax.get_yticklabels()[1].set(fontsize=7, linespacing=0.8)
    ax.tick_params(length=0)
    ax.set_title(reward, fontsize=9)
save(fig, HERE / "gain.png", 300)

# solved-mean.png
fig, axes = plt.subplots(1, 3, figsize=(15, 5))
heatmaps(axes, mean, "Mean of the learners")
fig.suptitle(f"Layout solved at the last evaluation ({last:,} steps): share of the seeds ({SEEDS})", fontsize=10)
fig.tight_layout()
save(fig, HERE / "solved-mean.png")

# solved.png
fig, axes = plt.subplots(len(LEARNERS), 3, figsize=(7.2, 8.9))
for row, learner in zip(axes, LEARNERS):
    heatmaps(row, by_learner[learner], learner, digits=1, size=7, names=learner == LEARNERS[-1])  # shares of ten seeds
    for ax in row:
        ax.set_title(ax.get_title().replace(": ", "\n"), fontsize=8.5)
fig.tight_layout(w_pad=0.5)
save(fig, HERE / "solved.png", 250)

curves_figure(mean, HERE / "curves-mean.png")
for learner in LEARNERS:
    curves_figure(by_learner[learner], HERE / f"curves-{learner}.png")
