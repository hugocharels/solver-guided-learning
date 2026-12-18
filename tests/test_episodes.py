"""The start from the solver and dead-end termination."""
import random

import numpy as np
import pytest
from lle import Action

from sgl import episodes, layouts, solver

S, STAY = Action.SOUTH.value, Action.STAY.value


def t_star(env) -> float:
    return solver.t_star_of(env.world.world_string)[solver.key(env.world.get_state())]


@pytest.fixture(autouse=True)
def fresh_clock():
    episodes.clock.steps = 0


def test_jump_start_hands_over_a_state_of_the_plan_with_at_least_one_step_left():
    env = episodes.training(layouts.hand_written("late-help"), start="jump")  # shortest solution: 8 steps
    random.seed(0)
    left = set()
    for _ in range(200):
        env.reset()
        left.add(t_star(env))
    assert left == set(range(1, 9))  # every start from the true one (8 steps left) to one step before joint success


def test_reverse_curriculum_moves_the_start_back_with_the_clock():
    env = episodes.training(layouts.hand_written("late-help"), start="reverse", curriculum=1000)
    seen = []
    for steps in (0, 500, 999, 1000, 5000):
        episodes.clock.steps = steps
        env.reset()
        seen.append(t_star(env))
    assert seen == [1, 4, 8, 8, 8]  # one step before joint success at first, the true start from the end of the curriculum on


def test_the_clock_counts_the_learners_steps_only():
    env = episodes.training(layouts.hand_written("late-help"), start="reverse", curriculum=1000)
    env.reset()  # the solver plays 7 steps here
    assert episodes.clock.steps == 0
    env.step([STAY, STAY])
    assert episodes.clock.steps == 1


def test_a_reward_term_does_not_pay_the_learner_for_the_solvers_crossing():
    env = episodes.training(layouts.hand_written("late-help"), term="cooperation bonus", start="reverse", curriculum=1000)
    env.reset()  # the solver has made the crossing: one step is left, both agents exit
    plan = solver.plan(env.world.__class__(layouts.hand_written("late-help")), solver.t_star_of(layouts.hand_written("late-help")))
    assert float(np.sum(env.step(plan[-1]).reward)) == 3  # the environment reward of joint success, no bonus


def test_termination_cuts_at_the_dead_end_and_pays_nothing_for_it():
    alone = [S, STAY]  # on the temptation layout the helper starts in its beam, above an exit
    plain = episodes.training(layouts.hand_written("temptation"))
    plain.reset()
    step = plain.step(alone)
    assert float(np.sum(step.reward)) == 1 and not step.done  # LLE pays the exit and goes on
    cut = episodes.training(layouts.hand_written("temptation"), dead_end_termination=True)
    cut.reset()
    step = cut.step(alone)
    assert float(np.sum(step.reward)) == 0 and step.done


def test_termination_leaves_the_solution_alone():
    layout = layouts.hand_written("temptation")
    env = episodes.training(layout, dead_end_termination=True)
    env.reset()
    plan = solver.plan(env.world, solver.t_star_of(layout))
    steps = [env.step(a) for a in plan]
    assert [bool(s.done) for s in steps] == [False] * (len(plan) - 1) + [True] and float(np.sum(steps[-1].reward)) == 3


def test_termination_keeps_the_charge_of_t_star_shaping():
    alone = [S, STAY]
    shaped = episodes.training(layouts.hand_written("temptation"), term="T* shaping")
    shaped.reset()
    charge = float(np.sum(shaped.step(alone).reward)) - 1  # the environment pays 1 for the exit
    both = episodes.training(layouts.hand_written("temptation"), term="T* shaping", dead_end_termination=True)
    both.reset()
    step = both.step(alone)
    assert step.done and float(np.sum(step.reward)) == pytest.approx(charge) and charge < -3  # the exit is not paid, the charge stays


def test_a_death_ends_the_episode_with_its_reward():
    env = episodes.training(layouts.hand_written("hazard"), dead_end_termination=True)
    env.reset()
    step = env.step([STAY, S])  # the helped agent steps into the beam, which nobody blocks
    assert step.done and not all(env.world.get_state().agents_alive) and float(np.sum(step.reward)) == -1  # a death keeps LLE's -1
