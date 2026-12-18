"""The solver of large layouts against the exact one, on layouts small enough for both."""
import math

import pytest
from lle import Action, World, WorldState

from sgl import layouts, solver
from sgl.dense_solver import DenseCrossings, DenseTable

SMALL = [layouts.hand_written(n) for n in layouts.HAND_WRITTEN] + [layouts.dead_end_study(n) for n in layouts.DEAD_END_STUDY] + layouts.split("train", size=20)


@pytest.mark.parametrize("layout", SMALL)
def test_same_t_star_and_a_step_that_lowers_it(layout):
    world = World(layout)
    exact = solver.t_star(world)
    crossings = solver.crossings_left(world, exact)
    dense = DenseTable(layout, horizon=100, folder=None)  # 100 steps: more than any solution of these layouts
    for k, t in exact.items():
        assert dense[k] == t
        if not 0 < t < math.inf:
            assert dense.action(k) is None
            continue
        world.reset()
        world.set_state(WorldState(list(k[0]), list(k[1]), list(k[2])))
        world.step([Action(a) for a in dense.action(k)])  # LLE accepts the action, and it brings joint success one step closer
        assert exact[solver.key(world.get_state())] == t - 1
        assert dense.crossings(k) >= crossings[k]  # those of one solution: never below the fewest
    world.reset()
    start = solver.key(world.get_state())
    assert DenseCrossings(dense, start)[start] == crossings[start]


def test_the_horizon_cuts_the_search():
    layout = layouts.hand_written("exposure")  # shortest solution: 12 steps
    world = World(layout)
    world.reset()
    start = solver.key(world.get_state())
    assert DenseTable(layout, horizon=12, folder=None)[start] == 12 and DenseTable(layout, horizon=11, folder=None)[start] == math.inf


def test_the_array_is_kept_in_a_file(tmp_path):
    layout = layouts.hand_written("reference")
    first = DenseTable(layout, folder=tmp_path)
    assert first.file.exists() and (DenseTable(layout, folder=tmp_path).V == first.V).all()
