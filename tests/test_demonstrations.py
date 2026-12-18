"""The solver's stream and the four data interventions."""
import itertools

import pytest
import torch

from sgl import demonstrations, layouts, learners, pool, solver, training
from sgl.episodes import clock

ONE = [layouts.hand_written("reference")]  # shortest solution: 4 steps


def short(learner: str, **changes) -> training.Run:
    return training.Run(**(dict(learner=learner, train=ONE, evaluation=ONE, steps=200, eval_every=100) | changes))


def test_the_stream_plays_the_solvers_solutions_in_turn_without_counting_steps():
    three = layouts.split("train", size=3)
    lengths = [int(solver.t_star_of(l)[solver.key(_start(l))]) for l in three]
    clock.steps = 0
    passed = demonstrations.one_pass(three)
    assert len(passed) == sum(lengths) and clock.steps == 0
    assert [t.done for t in passed].count(True) == 3 and sum(float(t.reward.sum()) for t in passed) == 9  # each episode ends in joint success, worth 3
    endless = list(itertools.islice(demonstrations.stream(three), 2 * sum(lengths)))
    assert [t.done for t in endless].count(True) == 6


def _start(layout):
    from lle import World

    world = World(layout)
    world.reset()
    return world.get_state()


def test_the_stream_has_the_training_reward_and_the_true_start():
    plain = demonstrations.one_pass(ONE)
    shaped = demonstrations.one_pass(ONE, term="T* shaping", start="jump")  # the start rule is not applied to the stream
    assert len(shaped) == len(plain) == 4
    assert [round(float(t.reward.sum() - p.reward.sum()), 6) for t, p in zip(shaped, plain)] == [0.2] * 4


def test_replay_puts_one_solver_transition_in_the_memory_every_four_steps(tmp_path):
    seen = []
    original = demonstrations.add_replay

    def spy(trainer, make_stream, every):
        seen.append(trainer)
        return original(trainer, make_stream, every)

    demonstrations.add_replay = spy
    try:
        training.run(short("vdn", data=dict(kind="demonstration replay", every=4)), tmp_path)
    finally:
        demonstrations.add_replay = original
    assert len(seen[0].memory) == 200 + 200 // 4


def test_imitation_only_learns_the_solution_without_a_step_in_the_environment(tmp_path):
    final = training.run(short("vdn", steps=1000, eval_every=500, data=dict(kind="imitation only")), tmp_path)
    assert final["joint"] == 1 and (tmp_path / "train.csv").read_text().count("\n") == 1  # only the header: no training episode
    assert clock.steps == 0


@pytest.mark.parametrize("learner,data", [("ippo", dict(kind="imitation loss")), ("mappo", dict(kind="imitation loss", weight=0.5)), ("qmix", dict(kind="DQfD", pretrain=5)), ("dqn", dict(kind="demonstration replay")), ("ippo", dict(kind="imitation only"))])
def test_each_data_intervention_runs(learner, data, tmp_path):
    assert 0 <= training.run(short(learner, data=data), tmp_path)["joint"] <= 1


def test_a_data_intervention_on_the_wrong_learner_is_refused(tmp_path):
    for learner, kind in (("ippo", "demonstration replay"), ("vdn", "imitation loss"), ("mappo", "DQfD"), ("vdn", "replay")):
        with pytest.raises(AssertionError):
            training.run(short(learner, data=dict(kind=kind)), tmp_path / f"{learner}-{kind}")


def test_the_margin_loss_by_hand():
    q = torch.tensor([[[1.0, 2.0, 0.0]]])  # one state, one agent, three actions
    available = torch.tensor([[[True, True, False]]])
    assert demonstrations.margin_loss(q, torch.tensor([[1]]), available).item() == pytest.approx(0.0)  # the solver's action is best by more than the margin
    assert demonstrations.margin_loss(q, torch.tensor([[0]]), available).item() == pytest.approx(2.0 + 0.8 - 1.0)
