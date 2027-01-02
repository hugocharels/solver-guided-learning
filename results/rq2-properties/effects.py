# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib"]
# ///
"""How the gain of each method changes with each property of the layout, on the test layouts.

    uv run results/rq2-properties/effects.py

models-test.csv  the logistic models (scripts/rq2_analysis.py of the earlier repository): the rows "method x property"
                 are drawn, with their 95% bootstrap interval. `near_edge`: the method or the plain learner solves under
                 10% or over 90% of the layouts.
effects.png      one panel per property, one row per method, one mark per learner; hollow when near_edge.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common import LEARNER_COLOR, save  # noqa: E402

PROPERTIES = ["length of the solution", "way to the beam", "early exit", "delay", "waiting", "dead ends", "dead ends in random play", "deaths in random play"]
TERMS = {"tstar": "T* shaping", "stages": "crossings potential", "help_bonus": "cooperation bonus", "step_penalty": "step penalty", "pbrs": "PBRS"}
ROWS = {  # the two rewards are headings
    "environment": "environment reward:", "dead_end_stop": "dead-end termination", **TERMS, "jump_start": "jump-start", "reverse": "reverse curriculum",
    "demos": "demonstration replay", "imitation": "imitation only", "dqfd": "DQfD",
    "joint": "joint exit only:", **{f"{k}_only": v for k, v in TERMS.items()},
}
MARKS = {"DQN": "o", "VDN": "s", "QMIX": "D"}

models = pd.read_csv(HERE / "models-test.csv")
models = models[models.term.str.startswith("method x ")]
assert set(models.intervention) <= set(ROWS)
row = {x: i for i, x in enumerate(ROWS)}
limit = 1.05 * models[~models.near_edge][["low", "high"]].abs().to_numpy().max()  # an interval of a hollow mark may leave the panel

fig, axes = plt.subplots(2, 4, figsize=(7.2, 8.6), sharex=True, sharey=True, layout="constrained")
for ax, name in zip(axes.flat, PROPERTIES):
    for k, (learner, marker) in enumerate(MARKS.items()):
        color = LEARNER_COLOR[learner]
        for r in models[(models.term == f"method x {name}") & (models.learner == learner.lower())].itertuples():
            y = row[r.intervention] + 0.26 * (k - 1)
            ax.plot([r.low, r.high], [y, y], color=color, lw=1.2, alpha=0.5 if r.near_edge else 1)
            ax.plot(r.coefficient, y, marker, ms=3.4, color=color, mfc="white" if r.near_edge else color, mew=0.9)
    ax.axvline(0, color="#555555", lw=0.8)
    ax.set_title(name.replace(" in random", "\nin random"), fontsize=8)
    ax.set_xlim(-limit, limit)
    ax.grid(axis="x", color="#e5e5e5", lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=8, length=2)
    ax.spines[["top", "right"]].set_visible(False)
axes[0, 0].set_yticks(range(len(ROWS)), ROWS.values())
axes[0, 0].set_ylim(len(ROWS) - 0.4, -0.6)
handles = [plt.Line2D([], [], color=LEARNER_COLOR[l], marker=m, ms=4, lw=1.2, label=l) for l, m in MARKS.items()]
fig.legend(handles=handles, loc="outside lower center", ncol=3, frameon=False, fontsize=8.5, title_fontsize=8.5,
           title="change of the gain (log-odds): left, the method gains less where the property is high; right, more")
save(fig, HERE / "effects.png", 250)
