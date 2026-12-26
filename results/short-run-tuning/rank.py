"""The ranking of the tuning of the short runs: writes ranking.csv from curves.csv.gz.

    uv run python results/short-run-tuning/rank.py

curves.csv.gz  one row per run and evaluation of the plain learner on one validation layout (0 to 9), 50,000 steps:
               learner, setting (0 is the hand-set one), seed, layout, step, joint, exit_rate.

The score of a setting on a seed is the share of the run during which the layout is solved, mean of the ten layouts. The
three best settings of the first seed (400) and setting 0 get two more seeds. Rule, fixed before the runs: setting 0 is
kept unless another one is above it by at least 0.1 on the mean of the three seeds.
"""
import csv
import gzip
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
FIRST, SEEDS, MARGIN = 400, 3, 0.1

solved = defaultdict(list)
with gzip.open(HERE / "curves.csv.gz", "rt", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        solved[r["learner"], int(r["setting"]), int(r["seed"])].append(float(r["joint"]))
assert {len(v) for v in solved.values()} == {500}, "a setting lacks a layout or an evaluation"
score = {k: sum(v) / len(v) for k, v in solved.items()}

rows = []
for learner in ("DQN", "VDN", "QMIX"):
    mine = []
    for setting in range(20):
        got = [v for k, v in score.items() if k[:2] == (learner, setting)]
        mine.append(dict(learner=learner, setting=setting, seeds=len(got), first=round(score[learner, setting, FIRST], 4), mean=round(sum(got) / len(got), 4), kept=""))
    mine.sort(key=lambda r: -r["first"])
    full = [r for r in mine if r["seeds"] == SEEDS]
    hand, best = next(r for r in full if r["setting"] == 0), max(full, key=lambda r: r["mean"])
    kept = best if best["mean"] - hand["mean"] >= MARGIN else hand
    kept["kept"] = "kept"
    print(f"{learner}: setting {kept['setting']} kept, {kept['mean']} against {hand['mean']} for the hand-set one")
    rows += mine
with open(HERE / "ranking.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
