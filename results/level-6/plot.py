# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib"]
# ///
"""The figures of level 6, from the table of this folder.

    uv run results/level-6/plot.py

curves.csv  one row per run and evaluation: learner, method, reward, seed, step, joint (1 if the four agents exit at
            that evaluation), exit_rate (the share of the agents that exit), death. Runs of 1,000,000 steps, an
            evaluation every 10,000 steps. The figures keep the methods that have the five seeds on a learner; the
            table also has the methods run with one seed only.

mean-joint.png  joint success along training, mean of the seeds.
mean-exit.png   the share of the agents that exit, the same way.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common import ENVIRONMENT, JOINT_ONLY, colour, label, legend_below, save, steps_axis, trailing  # noqa: E402

SEEDS = 5
LEARNERS = ["DQN", "VDN", "QMIX"]
GROUPS = {
    "reward": [("T* shaping", JOINT_ONLY), ("T* shaping", ENVIRONMENT), ("crossings potential", ENVIRONMENT), ("cooperation bonus", ENVIRONMENT), ("step penalty", ENVIRONMENT), ("PBRS", ENVIRONMENT)],
    "start state": [("jump-start", ENVIRONMENT), ("reverse curriculum", ENVIRONMENT)],
}
curves = pd.read_csv(HERE / "curves.csv").sort_values("step")
runs = curves.groupby(["learner", "method", "reward"]).seed.nunique()


def draw(column: str, what: str, path: Path):
    """Each seed is first averaged over its last five evaluations; the line is the mean of the seeds, the band goes
    from the lowest to the highest seed."""
    fig, axes = plt.subplots(len(LEARNERS), len(GROUPS), figsize=(10, 8), sharex=True, sharey=True)
    handles = {}
    for row, learner in zip(axes, LEARNERS):
        for ax, (group, methods) in zip(row, GROUPS.items()):
            for method, reward in [("plain", ENVIRONMENT), *methods]:
                assert runs[learner, method, reward] == SEEDS, (learner, method, reward)
                d = curves[(curves.learner == learner) & (curves.method == method) & (curves.reward == reward)]
                seeds = d.pivot(index="step", columns="seed", values=column).apply(trailing)
                (line,) = ax.plot(seeds.index, seeds.mean(axis=1), color=colour(method, reward), lw=1.8, label=label(method, reward))
                ax.fill_between(seeds.index, seeds.min(axis=1), seeds.max(axis=1), color=colour(method, reward), alpha=0.15, lw=0)
                handles[label(method, reward)] = line
            steps_axis(ax)
            ax.set_ylim(-0.03, 1.03)
            if learner == LEARNERS[0]:
                ax.set_title(group)
        row[0].set_ylabel(f"{learner}\n{what}")
    for ax in axes[-1]:
        ax.set_xlabel("training steps")
    fig.suptitle(f"Level 6: {what} at the evaluations, mean of {SEEDS} seeds (band: lowest to highest seed)", fontsize=11)
    legend_below(fig, list(handles.values()), 3)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    save(fig, path)


draw("joint", "joint success", HERE / "mean-joint.png")
draw("exit_rate", "share of the agents that exit", HERE / "mean-exit.png")
