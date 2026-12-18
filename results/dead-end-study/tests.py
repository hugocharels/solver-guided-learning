"""The statistical test of the dead-end termination study: writes tests.csv from curves.csv.

    uv run python results/dead-end-study/tests.py

For each layout and learner, the plain learner with termination against the plain learner, on the share of the run
during which the layout is solved (one number per run: the mean of `joint` over its evaluations). The runs of the two
are not paired: `sgl.statistics.family`, 30 comparisons, 10 seeds a side, margin 0.1.
"""
import csv
from collections import defaultdict
from pathlib import Path

from sgl import statistics

HERE = Path(__file__).parent
PLAIN, TERMINATION, SEEDS = "plain", "plain, dead-end termination", 10

evaluations = defaultdict(list)  # (layout, learner, method, seed) -> joint at each evaluation
with open(HERE / "curves.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        evaluations[r["layout"], r["learner"], r["method"], r["seed"]].append(float(r["joint"]))
scores = defaultdict(list)  # (layout, learner, method) -> the share of each run, in the order of the seeds
for (layout, learner, method, seed), joint in sorted(evaluations.items(), key=lambda kv: (kv[0][:3], int(kv[0][3]))):
    scores[layout, learner, method].append(sum(joint) / len(joint))
pairs = sorted({k[:2] for k in scores})
rows = statistics.family({pair: (scores[*pair, TERMINATION], scores[*pair, PLAIN]) for pair in pairs}, SEEDS, statistics.SOLVED_MARGIN)
columns = {"verdict": "verdict", "n_a": "seeds_termination", "n_b": "seeds_plain", "mean_a": "mean_termination", "mean_b": "mean_plain", "diff_mean": "diff_mean", "diff_iqm": "diff_iqm",
           "prob": "prob", "prob_low": "prob_low", "prob_high": "prob_high", "p": "p", "p_holm": "p_holm"}
with open(HERE / "tests.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["layout", "learner", *columns.values()])
    for (layout, learner), r in rows.items():
        w.writerow([layout, learner, *(f"{r[k]:.6g}" if isinstance(r[k], float) else r[k] for k in columns)])
print("better:", sum(r["verdict"] == "better" for r in rows.values()), "of", len(rows), "| worse:", sum(r["verdict"] == "worse" for r in rows.values()))
