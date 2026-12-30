"""The scripts of results/rq4 on invented scores, in a copy of the folder."""
import csv
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
KINDS, LEARNERS = ("chain", "two_helpers", "one_helper", "mutual"), ("dqn", "vdn", "qmix")
GAIN = {("chain", "stages_only"): 0.2, ("mutual", "reverse"): -0.1, ("chain", "help_bonus"): 0.02}  # clear, clear and negative, under the margin


def invented(path: Path, unfinished=()):
    rng, rows = np.random.default_rng(0), []
    for kind in KINDS:
        for learner in LEARNERS:
            for seed in range(5):
                pool = 0.3 + 0.3 * rng.random()  # shared by the methods: only a paired test sees a gain of 0.02
                for method in ("plain", "stages_only", "reverse", "step_penalty_only", "help_bonus"):
                    end = 1_000_000 if (kind, learner, method, seed) in unfinished else 2_000_000
                    for step in range(50_000, end + 1, 50_000):
                        # only the last five evaluations carry the gain; the ones before would reverse it
                        v = pool + (GAIN.get((kind, method), 0) if step > 1_750_000 else -2 * GAIN.get((kind, method), 0)) + 0.001 * rng.standard_normal()
                        rows.append(dict(layouts=f"7x7_{kind}:0+500", learner=learner, method=method, seed=seed, time_step=step, joint=v, fit_joint=0.9, exit_rate=0.5, death=0, wall_s=1))
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def analyse(tmp_path: Path, **kwargs) -> tuple[dict, list[dict]]:
    folder = tmp_path / "results" / "rq4"
    shutil.copytree(ROOT / "results" / "rq4", folder, ignore=shutil.ignore_patterns("*.csv", "*.png", "__pycache__"))
    invented(tmp_path / "table.csv", **kwargs)
    for script in (["import_table.py", tmp_path / "table.csv"], ["tests.py"]):
        subprocess.run([sys.executable, folder / script[0], *script[1:]], check=True, env=os.environ | {"PYTHONPATH": str(ROOT)})
    read = lambda name: list(csv.DictReader(open(folder / name, newline="", encoding="utf-8")))  # noqa: E731, SIM115
    return {(r["kind"], r["method"]): r for r in read("tests.csv")}, read("summary.csv")


def test_the_family_of_rq4(tmp_path):
    tests, summary = analyse(tmp_path)
    assert len(tests) == 16 and {r["pairs"] for r in tests.values()} == {"15"} and {r["baseline"] for r in tests.values()} == {"plain, environment reward"}
    assert tests["chain", "crossings potential"]["verdict"] == "better" and abs(float(tests["chain", "crossings potential"]["diff_mean"]) - 0.2) < 0.005
    assert tests["mutual", "reverse curriculum"]["verdict"] == "worse"
    small = tests["chain", "cooperation bonus"]
    assert float(small["p_holm"]) < 0.05 and small["verdict"] == "not separated"  # under the margin of 0.03
    assert sum(r["verdict"] == "not separated" for r in tests.values()) == 14
    assert len(summary) == 40 and {r["seeds"] for r in summary} == {"5"}


def test_nothing_is_decided_before_the_five_seeds(tmp_path):
    tests, summary = analyse(tmp_path, unfinished={("mutual", "qmix", "plain", 4)})
    assert {(r["verdict"], r["pairs"]) for r in tests.values()} == {("pending", "12")} and {r["seeds"] for r in summary} == {"4"}
