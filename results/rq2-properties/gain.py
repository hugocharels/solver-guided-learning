# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib", "numpy"]
# ///
"""The gain of three interventions on each test layout against three properties of the layout.

    uv run results/rq2-properties/gain.py

per-layout-test.csv.gz  one row per run and test layout: joint, mean of the last five networks (../rq1/import_test.py).
layout-properties-test.csv  the properties of the 500 test layouts (scripts/rq2_properties.py of the earlier repository).
gain.png  rows: interventions; columns: properties. The three interventions and the three properties were chosen before
          the test layouts were opened. A dot is a layout: joint success with the intervention minus with the plain
          learner on the same reward, the mean of DQN, VDN and QMIX and of ten seeds. Line: mean of the layouts of each
          value (values with fewer than ten layouts are put with the nearest one), with a 95% bootstrap interval.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from common import ENVIRONMENT, JOINT_ONLY, colour, save  # noqa: E402

ROWS = [("reverse", "plain", "reverse curriculum", ENVIRONMENT), ("stages_only", "plain_only", "crossings potential", JOINT_ONLY), ("tstar", "plain", "T* shaping", ENVIRONMENT)]
PROPERTIES = ["length of the solution", "way to the beam", "delay"]


def groups(values: pd.Series, least: int = 10) -> pd.Series:
    """Each value, the rare ones at the two ends put with the nearest value that has `least` layouts."""
    n = values.value_counts()
    common = n[n >= least].index
    return values.clip(common.min(), common.max())


if __name__ == "__main__":
    runs = pd.read_csv(HERE / "per-layout-test.csv.gz")
    z = pd.read_csv(HERE / "layout-properties-test.csv", index_col="layout")
    solved = runs.groupby(["method", "layout"]).joint.mean().unstack("method")
    assert list(solved.index) == list(z.index) and len(z) == 500
    rng = np.random.default_rng(0)
    fig, axes = plt.subplots(3, 3, figsize=(10.5, 7.2), sharey=True, sharex="col")
    for row, (method, plain, name, reward) in zip(axes, ROWS):
        gain, c = solved[method] - solved[plain], colour(name)
        for ax, p in zip(row, PROPERTIES):
            ax.plot(z[p] + rng.uniform(-0.25, 0.25, 500), gain, "o", ms=2.6, color=c, alpha=0.3, mew=0)
            by = gain.groupby(groups(z[p]))
            mean = by.mean()
            low, high = zip(*(np.percentile(rng.choice(g, (2000, len(g))).mean(1), [2.5, 97.5]) for _, g in by))
            ax.fill_between(mean.index, low, high, color=c, alpha=0.25, lw=0)
            ax.plot(mean.index, mean, color="black", lw=1.6)
            ax.axhline(0, color="#777777", lw=0.8)
            ax.spines[["top", "right"]].set_visible(False)
            print(f"{name}, {p}:", " ".join(f"{v:g}:{m:+.2f}({n})" for v, m, n in zip(mean.index, mean, by.size())))
        row[0].set_ylabel(f"{name},\n{reward}\ngain over plain", fontsize=9)
    for ax, p in zip(axes[-1], PROPERTIES):
        ax.set_xlabel(f"{p} (steps)")
    fig.tight_layout()
    save(fig, HERE / "gain.png")
