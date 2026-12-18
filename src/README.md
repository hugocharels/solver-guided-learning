# Code

[Home](../README.md)

The package `sgl`. It is added piece by piece; what is listed here is what is in the repository.

| File | What it does | Note |
| --- | --- | --- |
| [`sgl/solver.py`](sgl/solver.py) | The exact solver of a small layout: $T^*$ of every state, the dead ends, the plan, the crossings left. | [The solver](../docs/problem/solver.md) |
| [`sgl/layouts.py`](sgl/layouts.py) | Reads the layout files, cuts the generated ones in training, validation and test, and can draw them again. | [The layouts](../docs/problem/layouts.md) |

Not here yet: the solver of level 6, the interventions, the learners and the training code, the launcher of the experiments, the evaluation and the statistical tests.

## Run it

With [uv](https://docs.astral.sh/uv/), from the root of the repository. The only dependency is the Laser Learning Environment, version 2.13.0.

```
uv run pytest                      # the tests of tests/
uv run python -m sgl.layouts       # draws the 6,000 generated layouts again and compares them with the files
uv run figures/draw_layouts.py     # the pictures of the hand-written layouts and of level 6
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
