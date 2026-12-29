"""RQ3: the test of the combination that passed the pilot, and the count from the runs of RQ1.

    uv run python results/rq3/tests.py

curves.csv   the runs of the combinations, with the columns of ../rq1/curves.csv: three seeds of each combination (the
             pilot), ten of the reverse curriculum with the crossings potential on joint exit only.
final-test.csv  one row per run: joint success on the test layouts (../rq1/import_test.py).
summary.csv  joint success of each combination and of the single interventions, on the test layouts, the validation layouts and on the
             training layouts, for the seeds of the pilot and for the ten seeds.
tests.csv    the combination against the best single intervention (chosen on the validation layouts), the learners together, paired
             by learner and seed, on the test layouts and on the validation layouts. When its runs are in curves.csv, one
             intervention per layout against the best single one and against the combination, a family of its own (Holm).
             Its version with the same total was run after these results: differences and intervals, no test.
start-values.csv  VDN, last network, ten seeds: the mean value of the start states (the sum of the two agents' best Q-values)
             and the greedy episode, on the training layouts by intervention and on the validation layouts. Written once
             from the saved networks, on the workstation.

The count reads ../rq2-properties/per-layout.csv.gz. A run solves a layout when at least three of its last five networks do.
"""
import csv
import gzip
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))
from sgl import statistics  # noqa: E402

LEARNERS, ENV, ONLY = ("DQN", "VDN", "QMIX"), "environment reward", "joint exit only"
COMBINATION, SINGLE = ("reverse curriculum + crossings potential", ONLY), ("crossings potential", ONLY)
PER_LAYOUT = ("one intervention per layout", "by layout")
SAME_TOTAL = ("one intervention per layout, same total", "by layout")

points = defaultdict(list)
for path in (HERE / "curves.csv", HERE.parent / "rq1" / "curves.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            points[(r["method"], r["reward"]), r["learner"], int(r["seed"])].append((int(r["step"]), float(r["joint"]), float(r["fit_joint"])))
score = {k: np.mean([p[1:] for p in sorted(v)[-5:]], axis=0) for k, v in points.items()}  # validation, training
on_test = {}
for path in (HERE / "final-test.csv", HERE.parent / "rq1" / "final-test.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        on_test |= {((r["method"], r["reward"]), r["learner"], int(r["seed"])): float(r["joint"]) for r in csv.DictReader(f)}
score = {k: (*v, on_test.get(k, np.nan)) for k, v in score.items()}

rows = []
for method in (PER_LAYOUT, SAME_TOTAL, COMBINATION, ("reverse curriculum + demonstration replay", ENV), ("crossings potential + demonstration replay", ONLY),
               SINGLE, ("reverse curriculum", ENV), ("demonstration replay", ENV), ("plain", ENV)):  # fmt: skip
    for seeds in (range(3), range(10)):
        if (method, "DQN", seeds[-1]) not in score:
            continue
        for i, layouts in ((2, "test"), (0, "validation"), (1, "training")):
            mean = [np.mean([score[method, l, s][i] for s in seeds]) for l in LEARNERS]
            if np.isnan(mean).any():  # not evaluated on the test layouts
                continue
            rows.append(dict(method=method[0], reward=method[1], seeds=len(seeds), layouts=layouts) | {l: round(m, 4) for l, m in zip(LEARNERS, mean)} | dict(mean=round(np.mean(mean), 4)))
with open(HERE / "summary.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)

of = lambda method, i: {(l, s): float(score[method, l, s][i]) for l in LEARNERS for s in range(10)}  # noqa: E731
tests = []  # method, baseline, layouts, test
for i, on in ((2, "test"), (0, "validation")):
    families = [[(COMBINATION, SINGLE)]]
    if (PER_LAYOUT, "DQN", 9) in score and not np.isnan(score[PER_LAYOUT, "DQN", 9][i]):
        families.append([(PER_LAYOUT, SINGLE), (PER_LAYOUT, COMBINATION)])
    for family in families:
        done = statistics.paired_family({pair: (of(pair[0], i), of(pair[1], i)) for pair in family}, 30)
        tests += [(*pair, on, done[pair]) for pair in family]
if (SAME_TOTAL, "DQN", 9) in score:
    pairs = [(SAME_TOTAL, PER_LAYOUT), (SAME_TOTAL, SINGLE)]
    done = statistics.paired_family({pair: (of(pair[0], 0), of(pair[1], 0)) for pair in pairs}, 30)
    tests += [(*pair, "validation", done[pair] | dict(p="", p_holm="", verdict="not tested")) for pair in pairs]
with open(HERE / "tests.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["method", "baseline", "score", *tests[0][3]])
    for method, baseline, on, test in tests:
        w.writerow([", ".join(method), ", ".join(baseline), on, *(f"{v:.6g}" if isinstance(v, float) else v for v in test.values())])
        print(method[0], "against", baseline[0], on, test)

solved = defaultdict(dict)  # learner, method -> seed -> the layouts it solves
with gzip.open(HERE.parent / "rq2-properties" / "per-layout.csv.gz", "rt", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["method"] not in ("plain", "plain_only", "imitation", "dqfd"):
            solved[r["learner"], r["method"]].setdefault(int(r["seed"]), {})[r["layout"]] = float(r["joint"])
rng = np.random.default_rng(0)
for learner in ("dqn", "vdn", "qmix"):
    a = np.array([[[runs[s][l] for l in sorted(runs[0])] for s in range(10)] for (who, _), runs in solved.items() if who == learner])  # method, seed, layout
    a = a[np.argsort(-a.mean((1, 2)))]  # best method first
    b = a >= 0.6
    mixed = np.mean([b[np.arange(10), rng.permutation(10)].any(0).mean() for _ in range(2000)])
    print(f"{learner}: solved by at least one of {len(b)} interventions, in one seed {b.any(0).mean():.3f}; by the best one alone {b[0].mean():.3f}; "
          f"by at least one of ten seeds of the best one {b[0].any(0).mean():.3f}, of the ten best interventions on ten seeds {mixed:.3f}")  # fmt: skip
