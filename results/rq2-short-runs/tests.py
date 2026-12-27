"""RQ2, hand-written layouts: each method against the plain learner on the same reward, on each layout (144 tests).

    uv run python results/rq2-short-runs/tests.py

The score of a run is the share of its 50 evaluations that solve the layout. DQN, VDN and QMIX are taken together: 30
runs a side, labels permuted within a learner (`statistics.pooled_family`). Reads curves.csv.gz, writes tests.csv.
"""
import csv
import gzip
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))
from sgl import statistics  # noqa: E402

LEARNERS, SEEDS, EVALUATIONS = ("DQN", "VDN", "QMIX"), 10, 50
LAYOUTS = ("reference", "temptation", "exposure", "detour", "hazard", "late help", "mutual dependence", "crossed exit")
METHODS = ("plain, dead-end termination", "T* shaping", "crossings potential", "cooperation bonus", "step penalty", "PBRS",
           "jump-start", "reverse curriculum", "demonstration replay")  # fmt: skip

runs = defaultdict(list)
with gzip.open(HERE / "curves.csv.gz", "rt", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        runs[r["layout"], r["method"], r["reward"], r["learner"], int(r["seed"])].append(float(r["joint"]))
score = defaultdict(list)
for (*case, _), joint in sorted(runs.items()):
    if len(joint) == EVALUATIONS:  # a run that is not finished is left out
        score[tuple(case)].append(sum(joint) / EVALUATIONS)

of = lambda *case: {l: score[*case, l] for l in LEARNERS}  # noqa: E731
cases = [(l, m, r) for r in ("environment reward", "joint exit only") for m in METHODS for l in LAYOUTS]
family = statistics.pooled_family({(l, m, r): (of(l, m, r), of(l, "plain", r)) for l, m, r in cases}, SEEDS, statistics.SOLVED_MARGIN)
columns = ["verdict", "n_a", "n_b", "mean_a", "mean_b", "diff_mean", "diff_iqm", "prob", "prob_low", "prob_high", "p", "p_holm", *(f"{l}_diff" for l in LEARNERS)]
with open(HERE / "tests.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["layout", "method", "reward", *columns])
    for case, row in family.items():
        w.writerow([*case, *(f"{v:.6g}" if isinstance(v, float) else v for v in (row.get(c, "") for c in columns))])
print(Counter(row["verdict"] for row in family.values()))
