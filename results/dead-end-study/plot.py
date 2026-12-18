# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib"]
# ///
"""The figures of the dead-end termination study, from the two tables of this folder.

    uv run results/dead-end-study/plot.py

curves.csv  one row per run and evaluation: layout, learner, method, seed, step, joint (1 if the greedy policy solves
            the layout at that evaluation), exit_rate, death. 600 runs of 100,000 steps, an evaluation every 1,000 steps.
tests.csv   one row per layout and learner: the test of termination against plain (verdict, means, p-values).

learning.png  the share of the run during which the layout is solved, plain next to termination.
curves.png    the share of the seeds that solve the layout at each evaluation.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common import COLOR, LEARNER_COLOR, LEARNERS, legend_below, save, steps_axis, trailing  # noqa: E402

PLAIN, TERMINATION = "plain", "plain, dead-end termination"
curves = pd.read_csv(HERE / "curves.csv")
tests = pd.read_csv(HERE / "tests.csv").set_index(["layout", "learner"])
layouts = ["beside exit", "between exits", "three exits", "exit on path", "hold the beam", "door"]
assert curves.groupby(["layout", "learner", "method"]).seed.nunique().eq(10).all(), "10 seeds for every layout, learner and method"

# learning.png: one number per run, the share of its evaluations at which the layout is solved
share = curves.groupby(["layout", "learner", "method", "seed"]).joint.mean()
fig, axes = plt.subplots(2, 3, figsize=(11, 7.5), sharey=True)
for ax, layout in zip(axes.flat, layouts):
    for i, learner in enumerate(LEARNERS):
        plain, cut = share[layout, learner, PLAIN], share[layout, learner, TERMINATION]
        ax.bar(i - 0.2, plain.mean(), 0.38, color=LEARNER_COLOR[learner])
        ax.bar(i + 0.2, cut.mean(), 0.38, color="white", edgecolor=LEARNER_COLOR[learner], hatch="////")
        ax.scatter([i - 0.2] * len(plain), plain, s=6, color="black", alpha=0.5, zorder=3)
        ax.scatter([i + 0.2] * len(cut), cut, s=6, color="black", alpha=0.5, zorder=3)
        star = " *" if tests.verdict[layout, learner] == "better" else ""
        ax.text(i, max(plain.max(), cut.max()) + 0.03, f"{cut.mean() - plain.mean():+.2f}{star}", ha="center", fontsize=8)
    ax.set_title(layout)
    ax.set_xticks(range(len(LEARNERS)), LEARNERS, fontsize=8)
    ax.set_ylim(0, 1.12)
for ax in axes[:, 0]:
    ax.set_ylabel("share of the run during which the layout\nis solved (dots: seeds; number: change)", fontsize=9)
fig.suptitle("Learning without and with dead-end termination, same number of training steps\n(* termination is better than plain by the test)", fontsize=11)
legend_below(fig, [Patch(color="#555555", label=PLAIN), Patch(facecolor="white", edgecolor="#555555", hatch="////", label=TERMINATION)], 2)
fig.tight_layout(rect=(0, 0.04, 1, 1))
save(fig, HERE / "learning.png")

# curves.png: the share of the seeds that solve the layout at each evaluation
solved = curves.groupby(["layout", "learner", "method", "step"]).joint.mean()
fig, axes = plt.subplots(len(LEARNERS), len(layouts), figsize=(13, 9), sharex=True, sharey=True)
for row, learner in zip(axes, LEARNERS):
    for ax, layout in zip(row, layouts):
        for method in (PLAIN, TERMINATION):
            line = trailing(solved[layout, learner, method])
            ax.plot(line.index, line.values, color=COLOR[method], lw=1.8, label=method)
        steps_axis(ax)
        ax.set_ylim(-0.03, 1.03)
    row[0].set_ylabel(learner)
for ax, layout in zip(axes[0], layouts):
    ax.set_title(layout, fontsize=10)
fig.supxlabel("training steps", y=0.06)
fig.supylabel("share of the seeds that solve the layout\n(greedy policy, every 1,000 steps, mean of the last 5 evaluations)", fontsize=9)
legend_below(fig, axes[0, 0].get_legend_handles_labels()[0], 2)
fig.tight_layout(rect=(0.02, 0.07, 1, 1))
save(fig, HERE / "curves.png")
