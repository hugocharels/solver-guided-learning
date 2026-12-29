# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas", "matplotlib", "numpy", "scipy"]
# ///
"""Three more measures of RQ1, from the tables of this folder: generalization at equal fit, learning speed, and how the
evaluation episodes end. Described, not tested.

    uv run results/rq1/measures.py

Equal fit. The target of a run is the final fit of the plain learner (mean of its last five evaluations on the training
layouts) with the same learner, reward and seed, so the same 500 training layouts. At the first evaluation where the fit
of the run reaches the target, its generalization is read (joint success on the validation layouts, that evaluation
alone). The plain learner is read the same way, at the first evaluation where it reaches its own final fit, so that the
two sides are single evaluations chosen by the same rule. A run that never reaches the target has no value.

Learning speed. The first evaluation (one every 50,000 steps) at which joint success on the validation layouts is at
least 0.3, and at least 0.5. The two levels were chosen after the runs.

measures.csv    one row per method and reward: the mean difference with the plain learner at the end of training and at
                equal fit, with 95% bootstrap intervals over the pairs of learner and seed; medians of the steps.
equal-fit.png   the two differences.
outcomes.png    how the episodes of the last evaluation end, on the validation layouts, mean of the seeds.
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1])]
from common import ENVIRONMENT, JOINT_ONLY, colour, label, legend_below, save  # noqa: E402
from sgl.statistics import bootstrap_mean  # noqa: E402

LAST, LEVELS = 5, (0.3, 0.5)
LEARNERS = ["DQN", "VDN", "QMIX"]
ENDS = {"all_exit": ("all agents exit", "#1aa37a"), "some_exit": ("some exit, others are still in", "#e8a000"), "death": ("an agent dies", "#e8454a"), "time_out": ("time runs out, nobody is out", "#bbbbbb")}


def per_run(curves: pd.DataFrame) -> pd.DataFrame:
    """One row per run: its score, its generalization at equal fit and the steps to each level (NaN: never), with the
    differences with the plain learner of the same learner, reward and seed."""
    run = ["learner", "method", "reward", "seed"]
    curves = curves.sort_values("step")
    score = curves.groupby(run)[["joint", "fit_joint"]].apply(lambda d: d.tail(LAST).mean())
    rows = []
    for who, d in curves.groupby(run):
        learner, _, reward, seed = who
        reached = d[d.fit_joint >= score.fit_joint[learner, "plain", reward, seed] - 1e-9].head(1)
        row = dict(zip(run, who)) | dict(end=score.joint[who], steps_fit=reached.step.max(), equal=reached.joint.max())
        for level in LEVELS:
            row[f"steps_{level}"] = d.step[d.joint >= level].min()
        rows.append(row)
    out = pd.DataFrame(rows)
    plain = out[out.method == "plain"].set_index(["learner", "reward", "seed"])
    for x in ("end", "equal"):
        out[f"{x}_diff"] = out[x] - plain[x].loc[list(zip(out.learner, out.reward, out.seed))].to_numpy()
    return out


def summary(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (method, reward), d in runs.groupby(["method", "reward"]):
        row = dict(method=method, reward=reward, runs=len(d), reach_fit=int(d.equal.notna().sum()), steps_fit=d.steps_fit.fillna(np.inf).median())
        for x in ("end", "equal"):
            row[f"{x}_diff"], row[f"{x}_low"], row[f"{x}_high"] = bootstrap_mean(d[f"{x}_diff"].dropna())
        row["above"] = int((d.equal_diff > 0).sum())
        for level in LEVELS:
            row[f"reach_{level}"], row[f"steps_{level}"] = int(d[f"steps_{level}"].notna().sum()), d[f"steps_{level}"].fillna(np.inf).median()
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["reward", "end_diff"], ascending=[True, False])


def equal_fit(table: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw=dict(width_ratios=[1, 1]))
    for ax, reward in zip(axes, (ENVIRONMENT, JOINT_ONLY)):
        d = table[(table.reward == reward) & (table.method != "plain")].reset_index(drop=True)
        for y, r in d.iterrows():
            for shift, x, face in ((-0.17, "end", "white"), (0.17, "equal", colour(r.method))):
                ax.plot([r[f"{x}_low"], r[f"{x}_high"]], [y + shift] * 2, color=colour(r.method), lw=1.6)
                ax.plot(r[f"{x}_diff"], y + shift, "o", ms=6.5, mec=colour(r.method), mfc=face, mew=1.6)
        ax.axvline(0, color="#555555", lw=0.8)
        ax.set_yticks(range(len(d)), [m if n == t else f"{m} ({n} of {t})" for m, n, t in zip(d.method, d.reach_fit, d.runs)])
        ax.set_ylim(len(d) - 0.5, -0.5)
        ax.set_title(reward)
        ax.set_xlabel("joint success on the validation layouts, minus the plain learner")
        ax.grid(axis="x", color="#e5e5e5", lw=0.6)
        ax.set_axisbelow(True)
    marks = [plt.Line2D([], [], marker="o", color="#555555", mfc=f, mew=1.6, ms=6.5, label=t) for f, t in (("white", "at the end of training"), ("#555555", "at equal fit"))]
    legend_below(fig, marks, 2)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    save(fig, HERE / "equal-fit.png")


def endings(ends: pd.DataFrame, order: list[tuple[str, str]]):
    fig, axes = plt.subplots(1, len(LEARNERS), figsize=(13, 6), sharex=True, sharey=True)
    for ax, learner in zip(axes, LEARNERS):
        means = ends[ends.learner == learner].groupby(["method", "reward"])[list(ENDS)].mean()
        for y, who in enumerate(order):
            left = 0.0
            for end, (_, shade) in ENDS.items():
                if who in means.index:  # DQfD is not run on DQN
                    ax.barh(y, means[end][who], left=left, color=shade, height=0.78, edgecolor="white", lw=0.5)
                    left += means[end][who]
        ax.set_title(learner)
        ax.set_xlim(0, 1)
        ax.set_xlabel("share of the validation layouts")
    axes[0].set_yticks(range(len(order)), [label(*m) for m in order])
    axes[0].set_ylim(len(order) - 0.5, -0.5)
    legend_below(fig, [plt.Rectangle((0, 0), 1, 1, color=c, label=t) for t, c in ENDS.values()], len(ENDS))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, HERE / "outcomes.png")


def check():
    """An invented method that is twice as fast as plain on the same path: ahead at the end, equal at equal fit."""
    step = np.arange(1, 41) * 50_000
    path = lambda t: np.clip(t / 2_000_000, 0, 1)  # noqa: E731
    rows = [dict(learner="DQN", method=m, reward=ENVIRONMENT, seed=0, step=s, fit_joint=path(k * s), joint=0.6 * path(k * s)) for m, k in (("plain", 0.5), ("fast", 1.0)) for s in step]
    fast = per_run(pd.DataFrame(rows)).set_index("method").loc["fast"]
    assert np.isclose(fast.end_diff, 0.285) and abs(fast.equal_diff) < 0.016 and fast.steps_fit == 950_000 and fast["steps_0.3"] == 1_000_000, fast


if __name__ == "__main__":
    check()
    runs = per_run(pd.read_csv(HERE / "curves.csv"))
    table = summary(runs)
    table.round(4).to_csv(HERE / "measures.csv", index=False, lineterminator="\n")
    print(table.round(3).to_string())
    print(runs[runs.reward == ENVIRONMENT].pivot_table(index="method", columns="learner", values="equal_diff").round(2).to_string())
    ends = pd.read_csv(HERE / "outcomes.csv")
    assert np.allclose(ends[list(ENDS)].sum(axis=1), 1)
    print(ends.groupby(["reward", "method"])[list(ENDS)].mean().round(3).to_string())
    equal_fit(table)
    endings(ends, [(r.method, r.reward) for r in table.itertuples()])
