"""RQ4: the test fixed on 29 December 2026, before any run had finished (paper, section "RQ4: design").

    uv run python results/rq4/tests.py

curves.csv   one row per run and evaluation (import_table.py): `joint` on the 500 evaluation layouts of the kind, `fit_joint`
             on the 500 training layouts of the run.
summary.csv  joint success at the end of training (mean of the last five evaluations, then of the seeds), per kind and method.
tests.csv    on each kind, each intervention against the plain learner on the environment reward, on the evaluation layouts,
             the learners together, paired by learner and seed. One family of 16 comparisons (Holm), 15 pairs each;
             "pending" until the five seeds are there. The differences of one learner are numbers, not tests.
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
KINDS = ("chain", "two helpers", "one helper", "mutual")
PLAIN = ("plain", ENV)
INTERVENTIONS = (("crossings potential", ONLY), ("reverse curriculum", ENV), ("step penalty", ONLY), ("cooperation bonus", ENV))


def write(name: str, rows: list[dict]):
    with open(HERE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(dict.fromkeys(c for r in rows for c in r)), restval="", lineterminator="\n")
        w.writeheader()
        w.writerows({c: f"{v:.6g}" if isinstance(v, float) else v for c, v in r.items()} for r in rows)


points = defaultdict(list)
with open(HERE / "curves.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        points[r["kind"], (r["method"], r["reward"]), r["learner"], int(r["seed"])].append((int(r["step"]), float(r["joint"]), float(r["fit_joint"])))
score = {k: np.mean([p[1:] for p in sorted(v)[-5:]], axis=0) for k, v in points.items()}  # evaluation, training
seeds = sorted({k[3] for k in score})

rows = []
for kind in KINDS:
    for method in (PLAIN, *INTERVENTIONS):
        for i, layouts in enumerate(("evaluation", "training")):
            mean = [float(np.mean([score[kind, method, l, s][i] for s in seeds])) for l in LEARNERS]
            rows.append(dict(kind=kind, method=method[0], reward=method[1], seeds=len(seeds), layouts=layouts) | dict(zip(LEARNERS, mean)) | dict(mean=float(np.mean(mean))))
write("summary.csv", rows)

of = lambda kind, method: {(l, s): float(score[kind, method, l, s][0]) for l in LEARNERS for s in seeds}  # noqa: E731
family = statistics.paired_family({(kind, m): (of(kind, m), of(kind, PLAIN)) for kind in KINDS for m in INTERVENTIONS}, 15)
write("tests.csv", [dict(kind=kind, method=m[0], reward=m[1], baseline=", ".join(PLAIN)) | test for (kind, m), test in family.items()])
for (kind, m), test in family.items():
    print(f"{kind:12} {', '.join(m):38} {test['verdict']:14}" + (f" {test['diff_mean']:+.3f} [{test['diff_low']:+.3f}, {test['diff_high']:+.3f}], corrected p {test['p_holm']:.4f}" if "diff_mean" in test else f" {test['pairs']} of 15 pairs"))
