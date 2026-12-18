"""From the runs to the tables: collecting, evaluating the saved networks, the tests of RQ1."""
import csv
import dataclasses

import numpy as np
import pytest

from sgl import experiments, layouts, results


@pytest.fixture(scope="module")
def tiny(tmp_path_factory):
    """Two tiny tuning runs on three training layouts, finished, with their folders and tables in a temporary place."""
    tmp = tmp_path_factory.mktemp("tiny")
    three = layouts.split("train", size=3)
    runs = {name: dataclasses.replace(r, train=three, evaluation=layouts.split("validation", size=3), steps=60, eval_every=30) for name, r in experiments.runs("tuning", 100).items() if name in ("vdn/setting 0", "vdn/setting 16")}
    patch = pytest.MonkeyPatch()
    patch.setattr(experiments, "runs", lambda experiment, seed: runs if seed == 100 else {})
    patch.setattr(experiments, "RUNS", tmp / "runs")
    patch.setattr(results, "RESULTS", tmp / "results")
    patch.setattr(layouts, "SPLITS", {"train": range(0, 5000), "validation": range(5000, 5003), "test": range(5500, 5502)})
    experiments.main(["run", "tuning"])  # one job: in this process
    yield tmp
    patch.undo()


def test_collect_writes_one_row_per_run_and_evaluation(tiny):
    rows = results.collect("tuning")
    assert len(rows) == 4 and {r["method"] for r in rows} == {"setting 0", "setting 16"}
    assert {k: rows[0][k] for k in ("learner", "method", "reward", "seed", "step")} == dict(learner="VDN", method="setting 0", reward="environment reward", seed=100, step=30)
    assert (tiny / "results" / "tuning" / "curves.csv").read_text().startswith("learner,method,reward,seed,step,joint")


def test_collect_with_no_finished_run_leaves_no_table(tiny, monkeypatch):
    results.collect("tuning")
    monkeypatch.setattr(experiments, "RUNS", tiny / "nowhere")
    assert results.collect("tuning") == [] and not (tiny / "results" / "tuning" / "curves.csv").exists()


def test_final_plays_the_saved_networks_on_a_split(tiny):
    runs, per_layout = results.final("tuning", on="validation")
    assert len(runs) == 2 and runs[0]["networks"] == 2 and runs[0]["layouts"] == 3
    assert [r["layout"] for r in per_layout[:3]] == [5000, 5001, 5002] and all(r["t_star"] > 0 for r in per_layout)
    assert runs[0]["joint"] == pytest.approx(np.mean([r["joint"] for r in per_layout[:3]]))
    assert (tiny / "results" / "tuning" / "final-validation.csv").exists()


def test_the_test_layouts_must_be_opened_and_are_kept_apart(tiny):
    with pytest.raises(PermissionError):
        results.final("tuning", on="test")
    runs, _ = results.final("tuning", on="test", open_test=True)
    assert {r["set"] for r in runs} == {"test"} and runs[0]["layouts"] == 2
    results.final("tuning", on="validation")  # does not erase the test results
    assert (tiny / "results" / "tuning" / "final-test.csv").exists()


def test_final_and_tests_refuse_the_experiments_on_one_layout():
    with pytest.raises(ValueError):
        results.final("dead-end-study")
    with pytest.raises(ValueError):
        results.rq1_tests("rq2-short-runs")
