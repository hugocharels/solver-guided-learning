# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib"]
# ///
"""The figures of the 60 generated layouts of RQ2, from the tables of this folder.

    uv run results/rq2-generated-layouts/plot.py

properties.csv  the linear models of the gain on the properties (scripts/rq2_speed.py of the earlier repository).
speed.csv       the share of the run during which each layout is solved, mean of two seeds.

properties.png  the coefficients, mean of the learners: a row per method, a column per property.
speed.png       the shares over the 60 layouts, per learner and as the mean of the learners.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common import COLOR, ENVIRONMENT, JOINT_ONLY, save  # noqa: E402

METHODS = {
    "plain": "plain", "dead_end_stop": "plain, dead-end termination", "tstar": "T* shaping", "stages": "crossings potential", "help_bonus": "cooperation bonus",
    "step_penalty": "step penalty", "pbrs": "PBRS", "jump_start": "jump-start", "reverse": "reverse curriculum", "demos": "demonstration replay",
}
PROPERTIES = {
    "length of the solution": "solution\nlength", "way to the beam": "way to\nthe beam", "early exit": "early\nexit", "delay": "delay", "waiting": "waiting", "dead ends": "dead\nends",
    "dead ends in random play": "dead ends\n(random)", "deaths in random play": "deaths\n(random)",
}
REWARDS = [ENVIRONMENT, JOINT_ONLY]
MEAN = "mean of the learners"
names = [n.replace("dead-end ", "dead-end\n") for n in METHODS.values()]

# properties.png
models = pd.read_csv(HERE / "properties.csv")
models = models[~models.learner.isin(["dqn", "vdn", "qmix"])]
assert models.learner.nunique() == 1  # the mean of the learners
limit = models.coefficient.abs().max()
fig, axes = plt.subplots(2, 1, figsize=(5.7, 5.9), sharex=True, layout="constrained")
for ax, reward in zip(axes, REWARDS):
    cells = models[models.reward == reward].set_index(["method", "property"])
    ax.imshow(cells.coefficient.unstack().loc[list(METHODS), list(PROPERTIES)], cmap="RdBu", vmin=-limit, vmax=limit, aspect="auto")
    for i, x in enumerate(METHODS):
        for j, p in enumerate(PROPERTIES):
            c = cells.loc[(x, p)]
            leaves = c.low > 0 or c.high < 0
            ax.text(j, i, f"{c.coefficient:+.2f}", ha="center", va="center", fontsize=7.5, weight="bold" if leaves else "normal", color="white" if abs(c.coefficient) > 0.65 * limit else "black" if leaves else "#666666")
    ax.axhline(0.5, color="black", lw=1)
    ax.set_xticks(range(len(PROPERTIES)), PROPERTIES.values(), fontsize=7)
    ax.set_yticks(range(len(METHODS)), ["plain (share)", *names[1:]], fontsize=8)
    ax.get_yticklabels()[1].set(fontsize=7, linespacing=0.8)
    ax.tick_params(length=0)
    ax.set_title(reward, fontsize=9)
save(fig, HERE / "properties.png", 300)

# speed.png
share = pd.read_csv(HERE / "speed.csv").set_index(["learner", "method", "reward", "layout"]).share.unstack("learner")
assert share.notna().all().all()
share = share.rename(columns=str.upper)[["DQN", "VDN", "QMIX"]].assign(**{MEAN: lambda t: t.mean(axis=1)})
fig, axes = plt.subplots(4, 2, figsize=(7.2, 9), sharex=True, sharey=True)
for row, who in zip(axes, share):
    for ax, reward in zip(row, REWARDS):
        boxes = ax.boxplot(
            [share[who][x, reward] for x in METHODS], orientation="horizontal", patch_artist=True, widths=0.65, medianprops=dict(color="black"),
            showmeans=True, meanprops=dict(marker="D", markersize=3.5, markerfacecolor="white", markeredgecolor="black"), flierprops=dict(markersize=2),
        )
        for box, method in zip(boxes["boxes"], METHODS.values()):
            box.set(facecolor=COLOR[method], alpha=0.75)
        ax.set_title(f"{who}, {reward}", fontsize=8.5)
        ax.set_xlim(-0.02, 1.02)
        ax.tick_params(labelsize=8)
axes[0, 0].set_yticks(range(1, len(METHODS) + 1), names)
axes[0, 0].get_yticklabels()[1].set(fontsize=6.8, linespacing=0.75)
axes[0, 0].invert_yaxis()
fig.supxlabel("share of the run during which the layout is solved", fontsize=8.5)
fig.tight_layout(h_pad=0.5, w_pad=0.6)
save(fig, HERE / "speed.png", 250)
