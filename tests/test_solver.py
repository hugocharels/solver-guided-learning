"""The solver on the hand-written layouts, whose shortest solutions are known."""
import math

import pytest
from lle import Action, World

from sgl import layouts, solver

T_STAR = {"reference": 4, "temptation": 4, "exposure": 12, "detour": 5, "hazard": 5, "late-help": 8, "mutual-dependence": 4, "crossed-exit": 6,
          "beside-exit": 7, "between-exits": 5, "three-exits": 4, "exit-on-path": 7, "hold-the-beam": 4, "door": 8}


def text(name: str) -> str:
    return layouts.hand_written(name) if name in layouts.HAND_WRITTEN else layouts.dead_end_study(name)


@pytest.mark.parametrize("name", T_STAR)
def test_the_plan_reaches_joint_success_in_t_star_steps(name):
    world = World(text(name))
    table = solver.t_star(world)
    world.reset()
    assert table[solver.key(world.get_state())] == T_STAR[name]
    plan = solver.plan(world, table)
    assert len(plan) == T_STAR[name]
    world.reset()
    for i, action in enumerate(plan):  # each step of the plan lowers T* by one
        world.step([Action(a) for a in action])
        assert table[solver.key(world.get_state())] == T_STAR[name] - i - 1
    assert all(agent.has_arrived for agent in world.agents)


@pytest.mark.parametrize("name", T_STAR)
def test_every_layout_requires_a_crossing_and_has_dead_ends(name):
    world = World(text(name))
    table = solver.t_star(world)
    crossings = solver.crossings_left(world, table)
    world.reset()
    start = solver.key(world.get_state())
    assert crossings[start] == (2 if name == "mutual-dependence" else 1)  # two lasers: each agent crosses once
    assert all(crossings[k] == 0 for k, t in table.items() if t == 0)
    dead = solver.dead_ends(table)
    assert dead and all(table[k] == math.inf and all(k[2]) for k in dead)


def test_no_action_from_a_goal_or_a_dead_end():
    world = World(layouts.hand_written("temptation"))
    table = solver.t_star(world)
    world.reset()
    world.step([Action.SOUTH, Action.STAY])  # the helper leaves through the exit below it: nobody can block the beam any more
    assert table[solver.key(world.get_state())] == math.inf and solver.solver_action(world, table) is None
