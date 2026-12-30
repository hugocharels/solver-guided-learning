"""curves.csv of this folder from the table of the earlier repository, whose workstation makes the runs of RQ4.

    uv run python results/rq4/import_table.py <earlier repository>/research/solver-guided-learning/results/rq4/curves.csv

Same rows, with the names of this repository. Only whole seeds are taken (60 finished runs: 4 kinds, 3 learners, 5 methods),
so that every mean is over the same seeds; the seeds left out are printed.
"""
import csv
import sys
from collections import defaultdict
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
KIND = {"7x7_chain:0+500": "chain", "7x7_two_helpers:0+500": "two helpers", "7x7_one_helper:0+500": "one helper", "7x7_mutual:0+500": "mutual"}  # the label of the config; seed k trains on layouts 500 k to 500 k + 499
METHOD = {"plain": ("plain", "environment reward"), "stages_only": ("crossings potential", "joint exit only"), "reverse": ("reverse curriculum", "environment reward"),
          "step_penalty_only": ("step penalty", "joint exit only"), "help_bonus": ("cooperation bonus", "environment reward")}  # fmt: skip
LEARNERS = ("DQN", "VDN", "QMIX")
STEPS = list(range(50_000, 2_000_001, 50_000))

runs = defaultdict(list)
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        method, reward = METHOD[r["method"]]
        row = dict(kind=KIND[r["layouts"]], learner=r["learner"].upper(), method=method, reward=reward, seed=int(r["seed"]), step=int(r["time_step"]),
                   joint=r["joint"], exit_rate=r["exit_rate"], death=r["death"], fit_joint=r["fit_joint"])  # fmt: skip
        runs[row["seed"], row["kind"], row["learner"], method].append(row)
finished = {k: v for k, v in runs.items() if sorted(r["step"] for r in v) == STEPS}
planned = list(product(KIND.values(), LEARNERS, [m for m, _ in METHOD.values()]))
rows = []
for seed in range(5):
    count = sum((seed, *run) in finished for run in planned)
    if count == len(planned):
        rows += [r for run in planned for r in sorted(finished[seed, *run], key=lambda r: r["step"])]
    else:
        print(f"seed {seed} left out: {count} of its {len(planned)} runs are finished")
assert rows, "no whole seed yet"
with open(HERE / "curves.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
