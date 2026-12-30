# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib"]
# ///
"""The figures of RQ4, from curves.csv of this folder and final-test.csv of ../rq1.

    uv run results/rq4/plot.py

final.png  joint success on the evaluation layouts at the end of training (mean of the last five evaluations), one panel
           per kind of required cooperation. Bar: mean of the learners; one mark per learner, the mean of its seeds.
scale.png  the gain of each intervention over the plain learner on the environment reward: on the 5x5 test layouts of RQ1
           (ten seeds) against the 7x7 evaluation layouts of each kind. One mark per learner; on the dashed line the gain is the same.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.lines import Line2D

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common import ENVIRONMENT, JOINT_ONLY, colour, label, legend_below, save  # noqa: E402

KINDS = ("chain", "two helpers", "one helper", "mutual")
MARKER = {"DQN": "o", "VDN": "s", "QMIX": "^"}
PLAIN = ("plain", ENVIRONMENT)
INTERVENTIONS = [("crossings potential", JOINT_ONLY), ("reverse curriculum", ENVIRONMENT), ("step penalty", JOINT_ONLY), ("cooperation bonus", ENVIRONMENT)]
METHODS = [PLAIN, *INTERVENTIONS]
RUN = ["kind", "method", "reward", "learner", "seed"]

curves = pd.read_csv(HERE / "curves.csv").sort_values("step")
seeds = curves.seed.nunique()
large = curves.groupby(RUN).tail(5).groupby(RUN).joint.mean().groupby(RUN[:-1]).mean()  # kind, method, reward, learner
small = pd.read_csv(HERE.parent / "rq1" / "final-test.csv").groupby(RUN[1:-1]).joint.mean()  # method, reward, learner
learners = [Line2D([], [], marker=m, color="black", ls="", markersize=5, label=l) for l, m in MARKER.items()]

fig, axes = plt.subplots(1, 4, figsize=(11, 3), sharex=True, sharey=True)
for ax, kind in zip(axes, KINDS):
    for y, method in enumerate(METHODS):
        s = large[kind][method]
        ax.barh(y, s.mean(), color=colour(*method), height=0.72)
        for learner, marker in MARKER.items():
            ax.plot(s[learner], y, marker=marker, color="black", markersize=4, alpha=0.6)
        ax.text(0.98, y, f"{s.mean():.2f}", ha="right", va="center", fontsize=9)
    ax.set(title=kind, xlabel="joint success", xlim=(0, 1), ylim=(len(METHODS) - 0.4, -0.6))
    ax.set_yticks(range(len(METHODS)), [label(*m).replace(", ", ",\n") for m in METHODS])
legend_below(fig, learners, 3)
fig.suptitle(f"7x7 evaluation layouts, {seeds} seed{'s' * (seeds > 1)}", fontsize=10)
fig.tight_layout(rect=(0, 0.08, 1, 1))
save(fig, HERE / "final.png")

gains = [(kind, m, l, small[m][l] - small[PLAIN][l], large[kind][m][l] - large[kind][PLAIN][l]) for kind in KINDS for m in INTERVENTIONS for l in MARKER]
low, high = min(min(g[3:]) for g in gains + [(0,) * 5]) - 0.04, max(max(g[3:]) for g in gains) + 0.04
fig, axes = plt.subplots(1, 4, figsize=(11, 3.9), sharex=True, sharey=True)
for ax, kind in zip(axes, KINDS):
    ax.axhline(0, color="#bbbbbb", lw=0.8)
    ax.axvline(0, color="#bbbbbb", lw=0.8)
    ax.plot([low, high], [low, high], color="#bbbbbb", lw=0.8, ls="--")
    for k, method, learner, x, y in gains:
        if k == kind:
            ax.plot(x, y, marker=MARKER[learner], color=colour(*method), markeredgecolor="black", markeredgewidth=0.5, markersize=7, ls="")
    ax.set(title=kind, xlabel="gain on 5x5", xlim=(low, high), ylim=(low, high), aspect="equal")
axes[0].set_ylabel("gain on 7x7")
legend_below(fig, [Line2D([], [], marker="o", color=colour(*m), ls="", markersize=7, label=label(*m)) for m in INTERVENTIONS] + learners, 4)
fig.suptitle(f"gain over the plain learner on the environment reward, 7x7: {seeds} seed{'s' * (seeds > 1)}", fontsize=10)
fig.tight_layout(rect=(0, 0.14, 1, 1))
save(fig, HERE / "scale.png")
