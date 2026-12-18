"""The paired tests of RQ1, on invented scores. Apart from test_results.py, whose fixture replaces the runs of the experiments."""
import numpy as np

from sgl import experiments, results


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
    results._write(tmp_path / "rq1" / "final-test.csv", [dict(set="test", learner=l, method=m, reward="environment reward", seed=s, joint=pool[l, s] + (0.2 if m == "imitation only" else 0)) for l in ("DQN", "VDN") for m in ("plain", "imitation only") for s in range(10)])
    out = {(r["family"], r["method"], r["reward"]): r for r in results.rq1_tests()}
    assert {r["score"] for r in out.values()} == {"test"} and out["interventions", "imitation only", "environment reward"]["pairs"] == 20 and verdict("imitation only") == "pending"
