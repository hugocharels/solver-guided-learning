"""From the runs to the tables: collecting, evaluating the saved networks, the tests of RQ1."""
import csv
import dataclasses

import numpy as np
import pytest

from sgl import experiments, layouts, results


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """Two tiny runs of the dead-end study, finished, with their folders and the tables in a temporary place."""
    runs = {name: dataclasses.replace(r, steps=60, eval_every=30) for name, r in experiments.runs("dead-end-study", 0).items() if name.startswith("door/vdn/")}
    monkeypatch.setattr(experiments, "runs", lambda experiment, seed: runs if seed == 0 else {})
    monkeypatch.setattr(experiments, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(results, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(layouts, "SPLITS", {"train": range(0, 5000), "validation": range(5000, 5003), "test": range(5500, 5502)})
    experiments.main(["run", "dead-end-study"])
    return tmp_path


def test_collect_writes_one_row_per_run_and_evaluation(tiny):
    rows = results.collect("dead-end-study")
    assert len(rows) == 4 and {r["method"] for r in rows} == {"plain", "plain, dead-end termination"}
    assert rows[0] | {"joint": 0, "exit_rate": 0, "death": 0, "fit_joint": 0} == dict(layout="door", learner="VDN", method="plain", reward="environment reward", seed=0, step=30, joint=0, exit_rate=0, death=0, fit_joint=0)
    assert (tiny / "results" / "dead-end-study" / "curves.csv").read_text().startswith("layout,learner,method,reward,seed,step,joint")


def test_final_plays_the_saved_networks_on_a_split(tiny):
    runs, per_layout = results.final("dead-end-study", on="validation")
    assert len(runs) == 2 and runs[0]["networks"] == 2 and runs[0]["layouts"] == 3
    assert [r["layout"] for r in per_layout[:3]] == [5000, 5001, 5002] and all(r["t_star"] > 0 for r in per_layout)
    assert runs[0]["joint"] == pytest.approx(np.mean([r["joint"] for r in per_layout[:3]]))


def test_the_test_layouts_must_be_opened(tiny):
    with pytest.raises(PermissionError):
        results.final("dead-end-study", on="test")
    runs, _ = results.final("dead-end-study", on="test", open_test=True)
    assert {r["set"] for r in runs} == {"test"} and runs[0]["layouts"] == 2


def test_the_tests_of_rq1(tmp_path, monkeypatch):
    monkeypatch.setattr(results, "RESULTS", tmp_path)
    rng = np.random.default_rng(0)
    pool = {(l, s): 0.2 + 0.3 * rng.random() for l in ("DQN", "VDN", "QMIX") for s in range(10)}
    gain = {("demonstration replay", "environment reward"): 0.3, ("T* shaping", "environment reward"): 0.1, ("T* shaping", "joint exit only"): 0.1, ("step penalty", "environment reward"): -0.1}
    rows = []
    for name in experiments.runs("rq1", 0):
        who = results._who(name, 0)
        for seed in range(10):
            if (who["method"], seed) == ("reverse curriculum", 9):
                continue  # one seed of one method is not finished
            v = pool[who["learner"], seed] + gain.get((who["method"], who["reward"]), 0) + 0.01 * rng.standard_normal()
            rows += [who | dict(seed=seed, step=step, joint=v) for step in range(50_000, 300_000, 50_000)]
    results._write(tmp_path / "rq1" / "curves.csv", rows)
    out = {(r["family"], r["method"], r["reward"]): r for r in results.rq1_tests()}
    assert len([k for k in out if k[0] == "interventions"]) == 16 and len([k for k in out if k[0] == "rewards"]) == 6
    verdict = lambda method, reward="environment reward", family="interventions": out[family, method, reward]["verdict"]  # noqa: E731
    assert verdict("demonstration replay") == "better" and verdict("T* shaping") == "better" and verdict("step penalty") == "worse"
    assert verdict("PBRS") == "not separated" and verdict("reverse curriculum") == "pending"
    assert out["interventions", "DQfD", "environment reward"]["pairs"] == 20 and out["interventions", "DQfD", "environment reward"]["learners"] == "VDN QMIX"
    assert out["interventions", "T* shaping", "joint exit only"]["baseline"] == "plain, joint exit only" and verdict("T* shaping", "joint exit only") == "better"
    assert out["rewards", "T* shaping", "joint exit only"]["baseline"] == "T* shaping, environment reward" and verdict("T* shaping", "joint exit only", "rewards") == "not separated"
    assert {r["score"] for r in out.values()} == {"validation"}
    # with runs evaluated on the test layouts, only those scores count
    results._write(tmp_path / "rq1" / "final.csv", [dict(set="test", learner=l, method=m, reward="environment reward", seed=s, joint=pool[l, s] + (0.2 if m == "imitation only" else 0)) for l in ("DQN", "VDN") for m in ("plain", "imitation only") for s in range(10)])
    out = {(r["family"], r["method"], r["reward"]): r for r in results.rq1_tests()}
    assert {r["score"] for r in out.values()} == {"test"} and out["interventions", "imitation only", "environment reward"]["pairs"] == 20 and verdict("imitation only") == "pending"
