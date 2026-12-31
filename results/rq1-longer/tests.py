"""RQ1, three times longer: the test fixed on 31 December 2026, after seed 0 had been read and before any run of seeds 3 to 9
(paper, section "Statistics and 'better'", paragraph "Longer runs").

    uv run python results/rq1-longer/tests.py

curves.csv   one row per run and evaluation (import_table.py): `joint` on the 500 validation layouts, `fit_joint` on the
             500 training layouts of the run.
summary.csv  joint success after 2,000,000 and 6,000,000 steps (mean of the last five evaluations up to there, then of the
             seeds), per method, apart for seeds 0 to 2 (described only) and seeds 3 to 9 (tested).
tests.csv    on seeds 3 to 9 only, each intervention against the plain learner on the environment reward, at 6,000,000 steps,
             on the validation layouts, the learners together, paired by learner and seed. One family of 3 comparisons
             (Holm), 21 pairs each; "pending" until the seven seeds are there. The differences of one learner are numbers,
             not tests.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1]))
from sgl import statistics  # noqa: E402

LEARNERS, ENV, ONLY = ("DQN", "VDN", "QMIX"), "environment reward", "joint exit only"
PLAIN = ("plain", ENV)
INTERVENTIONS = (("crossings potential", ENV), ("crossings potential", ONLY), ("reverse curriculum", ENV))
DESCRIBED, TESTED = range(3), range(3, 10)
END = 6_000_000


def write(name: str, rows: list[dict]):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(dict.fromkeys(c for r in rows for c in r)), restval="", lineterminator="\n")
        w.writeheader()
        w.writerows({c: f"{v:.6g}" if isinstance(v, float) else v for c, v in r.items()} for r in rows)


points = defaultdict(list)
with open(HERE / "curves.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        points[(r["method"], r["reward"]), r["learner"], int(r["seed"])].append((int(r["step"]), float(r["joint"]), float(r["fit_joint"])))
seeds = {k[2] for k in points}


def score(method, learner, seed, step):  # validation, training
    return np.mean([p[1:] for p in sorted(points[method, learner, seed]) if p[0] <= step][-5:], axis=0)


rows = []
for group in (DESCRIBED, TESTED):
    there = [s for s in group if s in seeds]
    for step in (2_000_000, END) if there else ():
        for method in (PLAIN, *INTERVENTIONS):
            for i, layouts in enumerate(("validation", "training")):
                mean = [float(np.mean([score(method, l, s, step)[i] for s in there])) for l in LEARNERS]
                rows.append(dict(seeds=" ".join(map(str, there)), step=step, method=method[0], reward=method[1], layouts=layouts) | dict(zip(LEARNERS, mean)) | dict(mean=float(np.mean(mean))))
write("summary.csv", rows)

of = lambda method: {(l, s): float(score(method, l, s, END)[0]) for l in LEARNERS for s in TESTED if s in seeds}  # noqa: E731
family = statistics.paired_family({m: (of(m), of(PLAIN)) for m in INTERVENTIONS}, len(LEARNERS) * len(TESTED))
write("tests.csv", [dict(method=m[0], reward=m[1], baseline=", ".join(PLAIN)) | test for m, test in family.items()])
for m, test in family.items():
    print(f"{', '.join(m):40} {test['verdict']:14}" + (f" {test['diff_mean']:+.3f} [{test['diff_low']:+.3f}, {test['diff_high']:+.3f}], corrected p {test['p_holm']:.4f}" if "diff_mean" in test else f" {test['pairs']} of 21 pairs"))
