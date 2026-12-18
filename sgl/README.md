# Code

[Home](../README.md)

The package `sgl` (`from sgl import solver, layouts`). It is added piece by piece; what is listed here is what is in the repository.

| File | What it does | Note |
| --- | --- | --- |
| [`solver.py`](solver.py) | The exact solver of a small layout: $T^*$ of every state, the dead ends, the plan, the crossings left. | [The solver](../docs/problem/solver.md) |
| [`dense_solver.py`](dense_solver.py) | The solver of a layout too large for `solver.py`, used for level 6: $T^*$ of every placement of the agents, in one array kept in a file. | [Level 6](../docs/experiments/level-6.md) |
| [`environment.py`](environment.py) | The plain environment of a layout: LLE with its own reward, the one of every evaluation. | [The environment](../docs/problem/environment.md) |
| [`rewards.py`](rewards.py) | The two rewards and the five reward interventions, as wrappers around the environment. | [The two rewards](../docs/problem/rewards.md), [interventions](../docs/interventions/interventions.md) |
| [`episodes.py`](episodes.py) | Jump-start, the reverse curriculum and dead-end termination, and `training`, the training environment of a layout with its reward and interventions. | [Jump-start](../docs/interventions/jump-start.md), [reverse curriculum](../docs/interventions/reverse-curriculum.md), [dead-end termination](../docs/interventions/dead-end-termination.md) |
| [`layouts.py`](layouts.py) | Reads the layout files, cuts the generated ones in training, validation and test, and can draw them again. | [The layouts](../docs/problem/layouts.md) |

Not here yet: the data interventions, the learners and the training code, the launcher of the experiments, the evaluation and the statistical tests.

## Run it

From the root of the repository, after `uv sync` ([install](../README.md#install)).

```
uv run pytest                      # the tests of tests/
uv run python -m sgl.layouts       # draws the 6,000 generated layouts again and compares them with the files
uv run python -m sgl.dense_solver layouts/level-6.txt   # builds the array of level 6 in cache/ (363 MB, about 17 minutes)
uv run figures/draw_layouts.py     # the pictures of the hand-written layouts and of level 6
uv run figures/reward_example.py   # the worked example of the reward terms: its table and pictures
```

## An example

```python
from lle import World
from sgl import layouts, solver

world = World(layouts.hand_written("temptation"))
table = solver.t_star(world)                  # state -> T*
world.reset()
print(table[solver.key(world.get_state())])   # 4: the shortest solution has four steps
print(solver.plan(world, table))              # its joint actions
print(len(solver.dead_ends(table)))           # the states from which joint success is no longer possible
```
