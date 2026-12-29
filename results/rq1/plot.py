# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib"]
# ///
"""The figures of RQ1, from the table of this folder, with the seeds that are finished (one seed is enough).

    uv run results/rq1/plot.py

curves.csv  one row per run and evaluation: learner, method, reward, seed, step, joint (joint success of the greedy
            policy on the 500 validation layouts), exit_rate, death, fit_joint (the same policy on the 500 layouts it
            trains on). Runs of 2,000,000 steps, an evaluation every 50,000 steps.

final-test.csv  one row per run: joint success of its last five networks on the 500 test layouts (import_test.py).

The score of a run is the mean of its last five evaluations; a figure shows the mean of the seeds, and each seed
when there are several.

final.png                  the score of each method on the test layouts (bar) and on its training layouts (mark).
curves.png                 joint success on the validation layouts along training.
fit-vs-generalization.png  the score on the training layouts against the score on the test layouts.
summary.csv                the scores on the test, validation and training layouts.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common import ENVIRONMENT, JOINT_ONLY, colour, label, legend_below, save, steps_axis  # noqa: E402

LAST = 5
LEARNERS = ["DQN", "VDN", "QMIX"]
TERMS = ["T* shaping", "crossings potential", "cooperation bonus", "step penalty", "PBRS"]
GROUPS = {
    "reward terms, environment reward": [("plain", ENVIRONMENT), *[(t, ENVIRONMENT) for t in TERMS]],
    "reward terms, joint exit only": [("plain", JOINT_ONLY), *[(t, JOINT_ONLY) for t in TERMS]],
    "start state and episode": [("plain", ENVIRONMENT), ("plain, dead-end termination", ENVIRONMENT), ("jump-start", ENVIRONMENT), ("reverse curriculum", ENVIRONMENT)],
    "data": [("plain", ENVIRONMENT), ("demonstration replay", ENVIRONMENT), ("imitation only", ENVIRONMENT), ("DQfD", ENVIRONMENT)],
}
METHODS = list(dict.fromkeys(m for group in GROUPS.values() for m in group))  # every method once, in the order of the panels

curves = pd.read_csv(HERE / "curves.csv").sort_values("step")
assert set(zip(curves.method, curves.reward)) == set(METHODS), "a method of the table is not drawn"
assert (curves.groupby(["learner", "method", "reward", "seed"]).step.count() == 40).all(), "a run does not have its 40 evaluations"
seeds = sorted(curves.seed.unique())
SEEDS = f"seed {seeds[0]} only" if len(seeds) == 1 else f"mean of {len(seeds)} seeds"
# one row per run: its score on the validation layouts and on its training layouts
score = curves.groupby(["learner", "method", "reward", "seed"])[["joint", "fit_joint"]].apply(lambda d: d.tail(LAST).mean()).reset_index()
score = score.merge(pd.read_csv(HERE / "final-test.csv")[["learner", "method", "reward", "seed", "joint"]].rename(columns={"joint": "test"}), how="left", validate="1:1")
assert score.test.notna().all(), "a run has no score on the test layouts"
for _, n in score.groupby(["learner", "method", "reward"]).seed.count().items():
    assert n == len(seeds), "a method lacks a seed: the means would not be over the same seeds"


def of(table, learner, method, reward):
    return table[(table.learner == learner) & (table.method == method) & (table.reward == reward)]


def final():
    fig, axes = plt.subplots(1, len(LEARNERS), figsize=(12, 6), sharex=True, sharey=True)
    for ax, learner in zip(axes, LEARNERS):
        for y, (method, reward) in enumerate(METHODS):
            d = of(score, learner, method, reward)
            if d.empty:  # DQfD is not run on DQN
                continue
            ax.barh(y, d.test.mean(), color=colour(method, reward), height=0.75)
            ax.plot(d.fit_joint.mean(), y, marker="|", color="black", markersize=11, markeredgewidth=1.6, ls="")
            if len(d) > 1:
                ax.plot(d.test, [y] * len(d), marker="o", color="black", markersize=2.5, ls="", alpha=0.6)
        ax.axvline(of(score, learner, "plain", ENVIRONMENT).test.mean(), color="#555555", lw=0.8, ls=":")
        ax.set_yticks(range(len(METHODS)), [label(*m) for m in METHODS])
        ax.set_ylim(len(METHODS) - 0.5, -0.5)
        ax.set_xlim(0, 1)
        ax.set_title(learner)
        ax.set_xlabel("joint success")
    fig.suptitle(f"RQ1: joint success at the end of training (mean of the last {LAST} evaluations), {SEEDS}", fontsize=11)
    handles = [plt.Rectangle((0, 0), 1, 1, color="#999999", label="on the 500 test layouts (never trained on)"),
               Line2D([], [], marker="|", color="black", ls="", markersize=11, markeredgewidth=1.6, label="on the 500 layouts it trains on"),
               Line2D([], [], color="#555555", lw=0.8, ls=":", label="plain, test layouts")]
    if len(seeds) > 1:
        handles.append(Line2D([], [], marker="o", color="black", ls="", markersize=2.5, label="one seed, test layouts"))
    legend_below(fig, handles, len(handles))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, HERE / "final.png")


def learning():
    fig, axes = plt.subplots(len(LEARNERS), len(GROUPS), figsize=(15, 9), sharex=True, sharey=True)
    handles = {}
    for row, learner in zip(axes, LEARNERS):
        for ax, (group, methods) in zip(row, GROUPS.items()):
            for method, reward in methods:
                d = of(curves, learner, method, reward)
                if d.empty:
                    continue
                runs = d.pivot(index="step", columns="seed", values="joint")
                (line,) = ax.plot(runs.index, runs.mean(axis=1), color=colour(method, reward), lw=1.8, label=label(method, reward))
                if len(seeds) > 1:
                    ax.fill_between(runs.index, runs.min(axis=1), runs.max(axis=1), color=colour(method, reward), alpha=0.15, lw=0)
                handles[label(method, reward)] = line
            steps_axis(ax)
            ax.set_ylim(-0.03, 1.03)
            if learner == LEARNERS[0]:
                ax.set_title(group, fontsize=10)
        row[0].set_ylabel(f"{learner}\njoint success")
    for ax in axes[-1]:
        ax.set_xlabel("training steps")
    band = "" if len(seeds) == 1 else " (band: lowest to highest seed)"
    fig.suptitle(f"RQ1: joint success on the validation layouts along training, {SEEDS}{band}", fontsize=11)
    legend_below(fig, list(handles.values()), 6)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, HERE / "curves.png")


def fit_generalization():
    fig, axes = plt.subplots(1, len(LEARNERS), figsize=(13, 6.3), sharex=True, sharey=True)
    handles = {}
    for ax, learner in zip(axes, LEARNERS):
        ax.plot([0, 1], [0, 1], color="#bbbbbb", lw=0.8)
        for method, reward in METHODS:
            d = of(score, learner, method, reward)
            if d.empty:
                continue
            handles[label(method, reward)] = ax.scatter(d.fit_joint.mean(), d.test.mean(), s=70, color=colour(method, reward), edgecolor="black", linewidth=0.6, marker="o" if reward == ENVIRONMENT else "s", label=label(method, reward), zorder=3)
        ax.set_xlim(0, 1.03)
        ax.set_ylim(0, 1.03)
        ax.set_aspect("equal")
        ax.set_title(learner)
        ax.set_xlabel("joint success on the layouts it trains on")
    axes[0].set_ylabel("joint success on the test layouts")
    fig.suptitle(f"RQ1: fit against generalization at the end of training, {SEEDS} (on the grey line both are equal)", fontsize=11)
    legend_below(fig, list(handles.values()), 6)
    fig.tight_layout(rect=(0, 0.14, 1, 1))
    save(fig, HERE / "fit-vs-generalization.png")


def summary():
    """summary.csv: the mean of the seeds, per method and learner, on the test, validation and training layouts."""
    table = score.groupby(["method", "reward", "learner"], as_index=False).agg(seeds=("seed", "count"), test=("test", "mean"), validation=("joint", "mean"), training=("fit_joint", "mean"))
    table.round(4).to_csv(HERE / "summary.csv", index=False, lineterminator="\n")
    print("written", HERE / "summary.csv")


summary()
final()
learning()
fit_generalization()
