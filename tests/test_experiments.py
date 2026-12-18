"""The experiments of the article: their runs, and the command that runs them."""
import dataclasses

import pytest

from sgl import experiments, layouts, learners


def test_the_number_of_runs_of_each_experiment():
    count = {name: len(experiments.runs(name, experiments.SEEDS[name][0])) for name in experiments.SEEDS}
    assert count == {"tuning": 100, "rq1": 53, "rq2-short-runs": 800, "dead-end-study": 60, "level-6": 27}
    assert len(experiments.runs("tuning", 101)) == len(experiments.runs("tuning", 102)) == 15  # the three best of each learner


def test_the_setting_kept_is_one_of_the_three_best():
    assert all(experiments.KEPT[learner] in experiments.BEST_THREE[learner] for learner in experiments.KEPT)


def test_rq1_gives_each_seed_its_own_layouts_and_every_method_the_same():
    first, second = experiments.runs("rq1", 0), experiments.runs("rq1", 1)
    assert first["vdn/plain"].train == layouts.split("train", size=500) and second["vdn/plain"].train == layouts.split("train", first=500, size=500)
    assert len({tuple(r.train) for r in first.values()}) == 1 and len({tuple(r.evaluation) for r in [*first.values(), *second.values()]}) == 1
    assert not set(first["vdn/plain"].train) & set(first["vdn/plain"].evaluation)


def test_every_method_of_a_learner_has_the_same_learner_settings():
    for name in ("rq1", "rq2-short-runs", "dead-end-study", "level-6"):
        by_learner = {}
        for r in experiments.runs(name, 0).values():
            by_learner.setdefault(r.learner, set()).add(str(sorted(r.params.items())))
        assert all(len(settings) == 1 for settings in by_learner.values()), name
    assert experiments.runs("rq1", 0)["vdn/T* shaping"].params == experiments.tuned("vdn") == experiments.setting("vdn", 16)


def test_the_settings_of_the_tuning_are_drawn_the_same_every_time():
    assert experiments.setting("vdn", 16) == dict(lr=7.04e-05, target_tau=0.0323, batch_size=128, memory_size=50_000, epsilon_fraction=0.25, gamma=0.99)
    assert experiments.setting("dqn", 0) == {"epsilon_fraction": 0.025} and experiments.setting("ippo", 0) == {}
    for learner in learners.LEARNERS:
        for i in range(experiments.SETTINGS):
            learners.resolve(learner, experiments.setting(learner, i))  # every key is a setting of the learner


def test_what_a_method_changes():
    runs = experiments.runs("rq1", 0)
    assert runs["dqn/plain"].method == {} and runs["dqn/plain"].data == {}
    assert runs["dqn/T* shaping, joint exit only"].method == {"term": "T* shaping", "joint_exit_only": True}  # discount 1
    assert runs["dqn/reverse curriculum"].method == {"start": "reverse", "curriculum": 1_000_000}
    assert runs["qmix/DQfD"].data["kind"] == "DQfD" and "dqn/DQfD" not in runs
    short = experiments.runs("rq2-short-runs", 0)
    assert short["hazard/vdn/crossings potential"].method == {"term": "crossings potential", "discount": 0.99}  # made before discount 1 became the rule
    assert short["hazard/vdn/demonstration replay"].data["kind"] == "demonstration replay" and short["hazard/ippo/imitation loss, joint exit only"].data["kind"] == "imitation loss"
    assert experiments.runs("level-6", 0)["vdn/step penalty"].method == {"term": "step penalty", "strength": 0.0008}


def test_the_folders_of_two_runs_never_coincide():
    for name in experiments.SEEDS:
        names = experiments.runs(name, experiments.SEEDS[name][0])
        assert len({experiments.folder(name, n, 0) for n in names}) == len(names)


def test_the_command_runs_what_is_left_and_skips_what_is_finished(tmp_path, monkeypatch, capsys):
    tiny = {name: dataclasses.replace(r, steps=60, eval_every=30) for name, r in experiments.runs("dead-end-study", 0).items() if name.startswith("door/vdn/")}
    monkeypatch.setattr(experiments, "runs", lambda experiment, seed: tiny)
    monkeypatch.setattr(experiments, "RUNS", tmp_path)
    experiments.main(["run", "dead-end-study", "--seed", "0", "--jobs", "2"])
    assert "2 runs, 0 finished, 2 to do" in capsys.readouterr().out
    assert all(experiments.is_finished(experiments.folder("dead-end-study", name, 0)) for name in tiny)
    experiments.main(["list", "dead-end-study", "--seed", "0"])
    assert "2 runs, 2 finished, 0 to do" in capsys.readouterr().out


def test_an_unknown_experiment_is_refused():
    with pytest.raises(ValueError):
        experiments.runs("rq7", 0)
