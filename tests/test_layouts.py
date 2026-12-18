"""The layout files and the splits."""
import itertools

import pytest
from lle import World

from sgl import layouts, solver


def test_six_thousand_different_generated_layouts_in_three_splits():
    files = sorted(p.name for p in (layouts.FOLDER / "generated").iterdir())
    assert files == [f"{i:04d}.txt" for i in range(6000)]
    assert len({layouts.generated(i) for i in range(6000)}) == 6000
    assert [len(r) for r in layouts.SPLITS.values()] == [5000, 500, 500] and sorted(itertools.chain(*layouts.SPLITS.values())) == list(range(6000))


def test_the_test_layouts_must_be_asked_for():
    with pytest.raises(PermissionError):
        layouts.split("test")
    assert layouts.split("test", size=2, open_test=True) == [layouts.generated(5500), layouts.generated(5501)]
    assert layouts.split("validation", first=498) == [layouts.generated(5498), layouts.generated(5499)]
    with pytest.raises(ValueError):
        layouts.split("train", first=4999, size=2)


def test_generated_layouts_require_cooperation():
    for layout in layouts.split("train", size=20):
        world = World(layout)
        assert (world.width, world.height, world.n_agents, len(world.laser_sources)) == (5, 5, 2, 1)
        table = solver.t_star(world)
        world.reset()
        start = solver.key(world.get_state())
        assert table[start] <= layouts.TIME_LIMIT and solver.crossings_left(world, table)[start] >= 1


def test_the_first_layouts_can_be_drawn_again():
    assert list(layouts.generate(30)) == layouts.split("train", size=30)


def test_the_other_layouts_load():
    assert len(layouts.HAND_WRITTEN) == 8 and len(layouts.DEAD_END_STUDY) == 6
    for name in layouts.HAND_WRITTEN:
        assert World(layouts.hand_written(name)).n_agents == 2
    for name in layouts.DEAD_END_STUDY:
        assert World(layouts.dead_end_study(name)).n_agents == 2
    level = World(layouts.level_6())
    assert (level.width, level.height, level.n_agents, len(level.laser_sources), level.n_gems) == (13, 12, 4, 3, 0)
