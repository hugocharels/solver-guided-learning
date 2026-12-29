"""Adds the runs of one intervention per layout to curves.csv of this folder: batch rq3layout of the earlier repository, and
rq3scale, the same with the reward of the layouts of the reverse curriculum halved.

    uv run python results/rq3/import_layout.py <earlier repository>/research/solver-guided-learning/results/<batch>/curves.csv

Run again, it replaces them. It stops if the 30 runs are not all there.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).parent
NAME = {"rq3layout": "one intervention per layout", "rq3scale": "one intervention per layout, same total"}[Path(sys.argv[1]).resolve().parent.name]
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    new = [dict(learner=r["learner"].upper(), method=NAME, reward="by layout", seed=r["seed"], step=r["time_step"], joint=r["joint"], exit_rate=r["exit_rate"], death=r["death"], fit_joint=r["fit_joint"]) for r in csv.DictReader(f)]
last = {(r["learner"], int(r["seed"])) for r in new if r["step"] == "2000000"}
assert last == {(l, s) for l in ("DQN", "VDN", "QMIX") for s in range(10)}, f"{len(last)} of the 30 runs are finished"
with open(HERE / "curves.csv", newline="", encoding="utf-8") as f:
    rows = [r for r in csv.DictReader(f) if r["method"] != NAME]
assert list(rows[0]) == list(new[0])
with open(HERE / "curves.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows + new)
