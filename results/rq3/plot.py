# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib"]
# ///
"""The figure of RQ3, from curves.csv of this folder and of ../rq1 (columns: see ../rq1/plot.py).

    uv run results/rq3/plot.py

final.png  joint success on the validation layouts at the end of training (mean of the last five evaluations), ten
           seeds: the plain learner, the two interventions of the combination, each alone, and the combination.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common import ENVIRONMENT, JOINT_ONLY, colour, save  # noqa: E402

BARS = [("plain", ENVIRONMENT, "plain", colour("plain")),
        ("reverse curriculum", ENVIRONMENT, "reverse curriculum", colour("reverse curriculum")),
        ("crossings potential", JOINT_ONLY, "crossings potential,\njoint exit only", colour("crossings potential", JOINT_ONLY)),
        ("reverse curriculum + crossings potential", JOINT_ONLY, "both together", "#30407a")]  # fmt: skip

curves = pd.concat([pd.read_csv(p) for p in (HERE / "curves.csv", HERE.parent / "rq1" / "curves.csv")]).sort_values("step")
score = curves.groupby(["learner", "method", "reward", "seed"]).joint.apply(lambda d: d.tail(5).mean())
fig, axes = plt.subplots(1, 3, figsize=(10, 2.6), sharex=True, sharey=True)
for ax, learner in zip(axes, ("DQN", "VDN", "QMIX")):
    for y, (method, reward, _, c) in enumerate(BARS):
        s = score[learner, method, reward]
        assert len(s) == 10
        ax.barh(y, s.mean(), color=c, height=0.72)
        ax.plot(s, [y] * 10, marker="o", color="black", markersize=2.5, ls="", alpha=0.6)
        ax.text(0.98, y, f"{s.mean():.2f}", ha="right", va="center", fontsize=9)
    ax.set(title=learner, xlabel="joint success, validation layouts", xlim=(0, 1), ylim=(3.6, -0.6))
    ax.set_yticks(range(4), [b[2] for b in BARS])
fig.tight_layout()
save(fig, HERE / "final.png")
