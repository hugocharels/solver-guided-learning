"""The ranking of the tuning: writes ranking.csv from curves.csv.

    uv run python results/tuning/rank.py

curves.csv  one row per run and evaluation of the plain learner: learner, setting (its number in
            `sgl.experiments.setting`), seed, step, joint (joint success on the 500 validation layouts), exit_rate.

The score of a run is joint success, mean of its last five evaluations; for a learner whose plain version never
reaches 0.01 on the first seed (IPPO), the exit rate instead. The settings are ranked by their score on the first
seed (100); the three best get two more seeds (101, 102), and the best mean of the three seeds is kept.
"""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
FIRST, LAST, SUCCEEDS = 100, 5, 0.01

evaluations = defaultdict(list)
with open(HERE / "curves.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        evaluations[r["learner"], int(r["setting"]), int(r["seed"])].append((int(r["step"]), float(r["joint"]), float(r["exit_rate"])))
score = {k: [sum(x[i] for x in sorted(v)[-LAST:]) / LAST for i in (1, 2)] for k, v in evaluations.items()}  # [joint, exit_rate]

rows = []
for learner in dict.fromkeys(k[0] for k in sorted(score, key=lambda k: ["DQN", "VDN", "QMIX", "IPPO", "MAPPO"].index(k[0]))):
    settings = sorted({i for (who, i, seed) in score if who == learner and seed == FIRST})
    by = 0 if max(score[learner, i, FIRST][0] for i in settings) >= SUCCEEDS else 1
    mine = []
    for i in settings:
        got = [score[k][by] for k in sorted(score) if k[:2] == (learner, i)]
        mine.append(dict(learner=learner, setting=i, ranked_by=("joint", "exit_rate")[by], seeds=len(got), first=round(score[learner, i, FIRST][by], 4), mean=round(sum(got) / len(got), 4), next=""))
    mine.sort(key=lambda r: -r["first"])
    for rank, r in enumerate(mine, 1):
        r["rank"] = rank
    for r in mine[:3]:
        r["next"] = "more seeds"
    max(mine[:3], key=lambda r: r["mean"])["next"] = "kept"
    rows += mine
with open(HERE / "ranking.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, ["learner", "setting", "rank", "ranked_by", "seeds", "first", "mean", "next"], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for r in rows:
    if r["next"] == "kept":
        print(f"{r['learner']}: setting {r['setting']} kept, mean of three seeds {r['mean']}")
