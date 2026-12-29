"""curves.csv and outcomes.csv of this folder from the tables of the earlier repository, whose workstation made the runs of RQ1.

    uv run python results/rq1/import_table.py <earlier repository>/research/solver-guided-learning/results/rq1b/curves.csv

(outcomes.csv is read next to it: how the validation episodes of the last evaluation of each run end.)
Same rows, with the names of this repository; it stops if the runs are not those of experiment rq1 (sgl/experiments.py).
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sgl import experiments, results  # noqa: E402

NAME = {"plain": "plain", "dead_end_stop": "plain, dead-end termination", "tstar": "T* shaping", "stages": "crossings potential", "help_bonus": "cooperation bonus",
        "step_penalty": "step penalty", "pbrs": "PBRS", "jump_start": "jump-start", "reverse": "reverse curriculum", "demos": "demonstration replay",
        "imitation": "imitation only", "dqfd": "DQfD"}  # fmt: skip
LEARNERS = ["DQN", "VDN", "QMIX"]

rows = []
with open(sys.argv[1], newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        only = r["method"].endswith("_only")
        assert r["layouts"] == "train:0+500", r["layouts"]  # the label of the config; seed k trains on layouts 500 k to 500 k + 499
        rows.append(dict(learner=r["learner"].upper(), method=NAME[r["method"].removesuffix("_only")], reward="joint exit only" if only else "environment reward",
                         seed=int(r["seed"]), step=int(r["time_step"]), joint=r["joint"], exit_rate=r["exit_rate"], death=r["death"], fit_joint=r["fit_joint"]))  # fmt: skip
rows.sort(key=lambda r: (LEARNERS.index(r["learner"]), r["method"], r["reward"], r["seed"], r["step"]))

who = lambda r: (r["learner"], r["method"], r["reward"])  # noqa: E731
planned = {who(results._who(name, 0)) for name in experiments.runs("rq1", 0)}
for seed in sorted({r["seed"] for r in rows}):  # only whole seeds: the figures take the mean of the same seeds for every method
    assert {who(r) for r in rows if r["seed"] == seed} == planned, f"seed {seed} does not have the 53 runs of the experiment"
results._write(Path(__file__).parent / "curves.csv", rows)

ENDS = {"both exit": "all_exit", "one exits alone": "some_exit", "an agent dies": "death", "time runs out": "time_out"}
with open(Path(sys.argv[1]).with_name("outcomes.csv"), newline="", encoding="utf-8") as f:
    ends = [dict(learner=r["learner"].upper(), method=NAME[r["method"].removesuffix("_only")], reward="joint exit only" if r["method"].endswith("_only") else "environment reward",
                 seed=int(r["seed"]), **{new: r[old] for old, new in ENDS.items()}) for r in csv.DictReader(f)]  # fmt: skip
ends.sort(key=lambda r: (LEARNERS.index(r["learner"]), r["method"], r["reward"], r["seed"]))
assert {(*who(r), r["seed"]) for r in ends} == {(*who(r), r["seed"]) for r in rows}, "outcomes.csv does not have the runs of curves.csv"
results._write(Path(__file__).parent / "outcomes.csv", ends)
