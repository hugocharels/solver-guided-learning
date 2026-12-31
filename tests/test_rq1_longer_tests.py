"""The scripts of results/rq1-longer on invented scores, in a copy of the folder."""
import csv
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GAIN = {"stages_only": 0.1, "stages": 0.02}  # clear, under the margin; the reverse curriculum gains nothing


def analyse(tmp_path: Path, unfinished=()) -> tuple[dict, list[dict]]:
    folder = tmp_path / "results" / "rq1-longer"
    shutil.copytree(ROOT / "results" / "rq1-longer", folder, ignore=shutil.ignore_patterns("*.csv", "*.png", "__pycache__"))
    rng, rows = np.random.default_rng(0), []
    for learner in ("dqn", "vdn", "qmix"):
        for seed in range(10):
            pool = 0.4 + 0.3 * rng.random()  # shared by the methods
            for method in ("plain", "stages", "stages_only", "reverse"):
                # the gain is in the last five evaluations of seeds 3 to 9 only: anything else that is read reverses it
                for step in range(50_000, (3_000_000 if (learner, method, seed) in unfinished else 6_000_000) + 1, 50_000):
                    gain = GAIN.get(method, 0) * (1 if step > 5_750_000 and seed > 2 else -3)
                    rows.append(dict(layouts="train:0+500", learner=learner, method=method, seed=seed, time_step=step, joint=pool + gain + 0.001 * rng.standard_normal(), fit_joint=0.9, exit_rate=0.5, death=0, wall_s=1))
    with open(tmp_path / "table.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for script in (["import_table.py", tmp_path / "table.csv"], ["tests.py"]):
        subprocess.run([sys.executable, folder / script[0], *script[1:]], check=True, env=os.environ | {"PYTHONPATH": str(ROOT)})
    read = lambda name: list(csv.DictReader(open(folder / name, newline="", encoding="utf-8")))  # noqa: E731, SIM115
    return {(r["method"], r["reward"]): r for r in read("tests.csv")}, read("summary.csv")


def test_the_family_of_the_longer_runs(tmp_path):
    tests, summary = analyse(tmp_path)
    assert len(tests) == 3 and {r["pairs"] for r in tests.values()} == {"21"} and {r["baseline"] for r in tests.values()} == {"plain, environment reward"}
    clear, small = tests["crossings potential", "joint exit only"], tests["crossings potential", "environment reward"]
    assert clear["verdict"] == "better" and abs(float(clear["diff_mean"]) - 0.1) < 0.005
    assert float(small["p_holm"]) < 0.05 and small["verdict"] == "not separated"  # under the margin of 0.03
    assert tests["reverse curriculum", "environment reward"]["verdict"] == "not separated"
    assert len(summary) == 32 and {r["seeds"] for r in summary} == {"0 1 2", "3 4 5 6 7 8 9"}


def test_nothing_is_decided_before_the_seven_seeds(tmp_path):
    tests, _ = analyse(tmp_path, unfinished={("qmix", "plain", 9)})
    assert {(r["verdict"], r["pairs"]) for r in tests.values()} == {("pending", "18")}
