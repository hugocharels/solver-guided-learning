"""The scores on the test layouts, from the table of the earlier repository's workstation (one row per run and layout).

    uv run python results/rq1/import_test.py <per-layout-test.csv.gz>

The test layouts were opened once, on 28 December 2026, for the 530 runs of RQ1 and the 48 of RQ3 (ledger of the earlier
repository, results/test-openings.jsonl). Writes final-test.csv in results/rq1/ and results/rq3/: one row per run, joint
success on the 500 test layouts, mean of its last five networks. `python -m sgl.results tests rq1` then reads it.
"""
import csv
import gzip
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
from sgl import experiments, results  # noqa: E402

NAME = {"plain": "plain", "dead_end_stop": "plain, dead-end termination", "tstar": "T* shaping", "stages": "crossings potential", "help_bonus": "cooperation bonus",
        "step_penalty": "step penalty", "pbrs": "PBRS", "jump_start": "jump-start", "reverse": "reverse curriculum", "demos": "demonstration replay",
        "imitation": "imitation only", "dqfd": "DQfD"}  # fmt: skip
PLACE = {"dqn": 0, "vdn": 1, "qmix": 2}


def who(r: dict) -> dict:
    only = r["method"].endswith("_only") or "_only+" in r["method"]
    method = " + ".join(NAME[x.removesuffix("_only")] for x in r["method"].split("+"))
    return dict(learner=r["learner"].upper(), method=method, reward="joint exit only" if only else "environment reward", seed=int(r["seed"]))


played, exits, run = defaultdict(dict), defaultdict(list), {}
with gzip.open(sys.argv[1], "rt", newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        assert r["set"] == "test" and 5500 <= int(r["layout"]) < 6000
        key = r["learner"], r["method"], int(r["seed"])
        assert r["layout"] not in played[key], "a run is there twice"
        played[key][r["layout"]] = float(r["joint"])
        exits[key].append(float(r["exit_rate"]))
        run[key] = who(r)
assert all(len(v) == 500 for v in played.values()), "a run is not evaluated on the 500 test layouts"
rows = [{"set": "test"} | run[k] | dict(joint=round(sum(played[k].values()) / 500, 6), exit_rate=round(sum(exits[k]) / 500, 6), networks=5, layouts=500)
        for k in sorted(played, key=lambda k: (PLACE[k[0]], k[1], k[2]))]  # fmt: skip
of = lambda r: (r["learner"], r["method"], r["reward"])  # noqa: E731
rq1 = [r for r in rows if "+" not in r["method"]]
planned = {of(results._who(name, 0)) for name in experiments.runs("rq1", 0)}
assert {(*of(r), r["seed"]) for r in rq1} == {(*m, s) for m in planned for s in range(10)}, "not the 530 runs of RQ1"
rq3 = [r for r in rows if "+" in r["method"]]
assert len(rq3) == 48, "not the 48 runs of RQ3"
results._write(HERE / "final-test.csv", rq1)
results._write(HERE.parent / "rq3" / "final-test.csv", rq3)
