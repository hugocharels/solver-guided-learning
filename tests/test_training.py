"""Short training runs: every learner runs, the files are written, a saved network gives the same evaluation again."""
import csv

import pytest

from sgl import evaluation, layouts, learners, pool, training
from sgl.episodes import clock


def short(learner: str, **changes) -> training.Run:
    one = [layouts.hand_written("reference")]
    return training.Run(**(dict(learner=learner, train=one, evaluation=one, steps=200, eval_every=100) | changes))


@pytest.mark.parametrize("learner", learners.LEARNERS)
def test_every_learner_trains_and_is_evaluated(learner, tmp_path):
    final = training.run(short(learner), tmp_path)
    assert final["n_episodes"] == 1 and 0 <= final["joint"] <= 1
    rows = list(csv.DictReader(open(tmp_path / "eval.csv")))
    assert [int(r["time_step"]) for r in rows] == [100, 200] and {"joint", "fit_joint", "exit_0", "exit_1"} <= set(rows[0])
    episodes = list(csv.DictReader(open(tmp_path / "train.csv")))
    assert int(episodes[-1]["time_step"]) == 200 and all(int(e["length"]) <= layouts.TIME_LIMIT for e in episodes)
    assert sorted(p.name for p in (tmp_path / "checkpoints").iterdir()) == ["step-100.pt", "step-200.pt"]


def test_only_the_last_five_networks_are_kept(tmp_path):
    training.run(short("vdn", steps=350, eval_every=50), tmp_path)
    assert sorted(int(p.stem.split("-")[1]) for p in (tmp_path / "checkpoints").iterdir()) == [150, 200, 250, 300, 350]


def test_a_saved_network_gives_the_same_evaluation_again(tmp_path):
    run = short("vdn", train=layouts.split("train", size=5), evaluation=layouts.split("validation", size=5), method=dict(term="T* shaping"))
    final = training.run(run, tmp_path)
    agent = learners.make("vdn", pool.make(run.train), run.params, run.steps).make_agent()  # a new agent, other weights
    evaluation.load(agent, tmp_path / "checkpoints" / "step-200.pt")
    again = evaluation.evaluate(agent, run.evaluation)
    assert again["episodes"] == final["episodes"] and [e["layout"] for e in again["episodes"]] == [0, 1, 2, 3, 4]


def test_an_evaluation_is_plain_and_leaves_the_clock(tmp_path):
    run = short("vdn", method=dict(start="reverse", curriculum=100, term="cooperation bonus"))
    training.run(run, tmp_path)
    assert clock.steps == 200  # the learner's steps, not those of the four evaluations


def test_an_unknown_setting_is_refused():
    with pytest.raises(ValueError):
        learners.resolve("vdn", {"entropy_coef": 0.1})
    with pytest.raises(ValueError):
        learners.resolve("sarsa", {})


def test_a_stopped_run_starts_again(tmp_path):
    run = short("vdn")
    training.run(run, tmp_path)
    (tmp_path / "eval-final.csv").unlink()  # as if the run had been killed after saving its networks
    assert training.run(run, tmp_path)["n_episodes"] == 1


def test_the_evaluation_environment_has_no_intervention():
    env = pool.make(layouts.split("train", size=2))
    layer, names = env, []
    while hasattr(layer, "wrapped"):
        names.append(type(layer).__name__)
        layer = layer.wrapped
    inner = [type(e).__name__ for e in layer.envs]
    assert set(names) <= {"TimeLimit", "AgentId"} and inner == ["LLE", "LLE"]
