"""curves.csv of this folder from the table of the earlier repository, whose workstation makes the longer runs of RQ1.

    uv run python results/rq1-longer/import_table.py <table>

<table>: research/solver-guided-learning/results/rq1long/curves.csv on the branch `long-runs` of that repository.
Same rows, with the names of this repository. Only whole seeds are taken (12 finished runs: 3 learners, 4 methods),
so that every mean is over the same seeds; the seeds left out are printed.
"""
import csv
import sys
from collections import defaultdict
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
METHOD = {"plain": ("plain", "environment reward"), "stages": ("crossings potential", "environment reward"),
          "stages_only": ("crossings potential", "joint exit only"), "reverse": ("reverse curriculum", "environment reward")}  # fmt: skip
LEARNERS = ("DQN", "VDN", "QMIX")
STEPS = list(range(50_000, 6_000_001, 50_000))

runs = defaultdict(list)
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        method, reward = METHOD[r["method"]]
        row = dict(learner=r["learner"].upper(), method=method, reward=reward, seed=int(r["seed"]), step=int(r["time_step"]),
                   joint=r["joint"], exit_rate=r["exit_rate"], death=r["death"], fit_joint=r["fit_joint"])  # fmt: skip
        runs[row["seed"], row["learner"], method, reward].append(row)
finished = {k: v for k, v in runs.items() if sorted(r["step"] for r in v) == STEPS}
planned = [(learner, *method) for learner, method in product(LEARNERS, METHOD.values())]
rows = []
for seed in range(10):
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
