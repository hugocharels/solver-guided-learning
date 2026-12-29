# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib"]
# ///
"""The figures of RQ3, from final-test.csv and curves.csv of this folder and of ../rq1.

    uv run results/rq3/plot.py

final.png  joint success on the test layouts at the end of training (mean of the last five networks), ten
           seeds: the plain learner, the two interventions of the combination, each alone, and the combination.
per-layout.png  the same on the validation layouts, with the two versions of one intervention per layout.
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
PER_LAYOUT = [("one intervention per layout", "by layout", "one per layout", "#c9a227"),
              ("one intervention per layout, same total", "by layout", "one per layout,\nsame total", "#e3cf8a")]

runs = pd.concat([pd.read_csv(p) for p in (HERE / "final-test.csv", HERE.parent / "rq1" / "final-test.csv")])
RUN = ["learner", "method", "reward", "seed"]
curves = pd.concat([pd.read_csv(p) for p in (HERE / "curves.csv", HERE.parent / "rq1" / "curves.csv")]).sort_values("step")
validation = curves.groupby(RUN).tail(5).groupby(RUN).joint.mean()


def draw(score, bars, layouts: str, name: str):
    fig, axes = plt.subplots(1, 3, figsize=(10, 0.6 + 0.5 * len(bars)), sharex=True, sharey=True)
    for ax, learner in zip(axes, ("DQN", "VDN", "QMIX")):
        for y, (method, reward, _, c) in enumerate(bars):
            s = score[learner, method, reward]
            assert len(s) == 10
            ax.barh(y, s.mean(), color=c, height=0.72)
            ax.plot(s, [y] * 10, marker="o", color="black", markersize=2.5, ls="", alpha=0.6)
            ax.text(0.98, y, f"{s.mean():.2f}", ha="right", va="center", fontsize=9)
        ax.set(title=learner, xlabel=f"joint success, {layouts} layouts", xlim=(0, 1), ylim=(len(bars) - 0.4, -0.6))
        ax.set_yticks(range(len(bars)), [b[2] for b in bars])
    fig.tight_layout()
    save(fig, HERE / name)


draw(runs.set_index(RUN).joint.sort_index(), BARS, "test", "final.png")
draw(validation, BARS + PER_LAYOUT, "validation", "per-layout.png")
