"""The check behind keeping the hand-set settings in the short runs: writes summary.csv from curves.csv.

    uv run python results/short-run-settings/summary.py

curves.csv  VDN on validation layouts 5,000 to 5,009, one layout per run, 50,000 steps, seeds 300 to 302, an
            evaluation every 1,000 steps: the plain learner and demonstration replay, on both rewards, with the
            hand-set settings and with the tuned ones. One row per run and evaluation.

summary.csv  for each settings, method and reward: the share of the run during which the layout is solved, mean of
             the 30 runs. An indication, not a test.
"""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
evaluations = defaultdict(list)
with open(HERE / "curves.csv", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        evaluations[r["settings"], r["method"], r["reward"], r["layout"], r["seed"]].append(float(r["joint"]))
shares = defaultdict(list)
for (settings, method, reward, *_), joint in evaluations.items():
    shares[settings, method, reward].append(sum(joint) / len(joint))
with open(HERE / "summary.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["settings", "method", "reward", "runs", "share_solved"])
    for (settings, method, reward), s in sorted(shares.items()):
        w.writerow([settings, method, reward, len(s), round(sum(s) / len(s), 2)])
        print(f"{settings:9s} {method:21s} {reward:19s} {len(s)} runs  {sum(s) / len(s):.2f}")
